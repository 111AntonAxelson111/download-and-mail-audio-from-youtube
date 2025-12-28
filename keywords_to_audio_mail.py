import yt_dlp
import os
from datetime import timedelta
import time





def create_audio_folder():
    """
    Creates a folder named 'folderAudio' in the same directory as the script.
    Returns the absolute path of the created folder.
    """
    current_dir = os.path.dirname(os.path.abspath(__file__))
    audio_folder = os.path.join(current_dir, "folderAudio")

    if not os.path.exists(audio_folder):
        os.makedirs(audio_folder)
        print(f" Created audio storage folder: {audio_folder}")
    else:
        print(f" Folder '{audio_folder}' already exists. Using existing folder.")

    return audio_folder

def func1(keywords: str, num_entries: int):
    """
    Searches YouTube for videos matching 'keywords' and returns a list of video URLs.
    """
    print(f" Searching YouTube for: {keywords} (Top {num_entries} results)")

    ydl_opts = {
        'quiet': True,
        'extract_flat': True,
        'force_generic_extractor': True
    }

    search_query = f"ytsearch{num_entries}:{keywords}"

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            results = ydl.extract_info(search_query, download=False)
            links = []
            for entry in results.get('entries', [])[:num_entries]:
                video_id = entry.get('url')
                if video_id.startswith("https://"):
                    links.append(video_id)
                else:
                    links.append(f"https://www.youtube.com/watch?v={video_id}")
            print(f"✅ Collected {len(links)} video links")
            return links
    except Exception as e:
        print(f"ERROR: Failed to fetch YouTube links. {e}")
        return []

def func2(video_url: str, audio_folder: str):
    """
    Downloads the audio from a given YouTube video URL and prints its duration.
    """
    print(f"\n⬇ Starting audio extraction for: {video_url}")

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(audio_folder, '%(title)s.%(ext)s'),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'quiet': True
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=False)
            duration = info.get('duration')
            if duration:
                readable_duration = str(timedelta(seconds=duration))
                print(f" Duration: {readable_duration}")
            else:
                print(" Duration: Unknown")

            ydl.download([video_url])
            print(f"Finished processing: {video_url}")
    except Exception as e:
        print(f"ERROR: Failed to download audio for {video_url}. {e}")


def get_audio_files(lis_keywords):
    
    num_entries = 1

    print("\n\n\n********** SYSTEM START **********")

    audio_folder = create_audio_folder()

    for keywords in lis_keywords:
        links = func1(keywords, num_entries)
        if links:
            print(f"▶️ Beginning audio extraction for {len(links)} videos...")
            for link in links:
                func2(link, audio_folder)
        else:
            print("No links found. Exiting.")

        print(f"All audio files saved in: {audio_folder}")
        print("********** SYSTEM COMPLETE **********")




def mail_audio():


    import smtplib
    from email.message import EmailMessage
    import os
    import math

    #google password or app password
    ACTUAL_PASSWORD=get_password()
    FROM_GMAIL = get_from_gmail() 


    
    def get_timestamp():
        return str(time.strftime("%Y-%m-%d %H:%M:"))

    CHUNK_SIZE = 20 * 1024 * 1024  # 20MB

    def split_file(file_path):
        """Splits the file into parts if it exceeds 20MB."""
        file_size = os.path.getsize(file_path)
        if file_size <= CHUNK_SIZE:
            return [file_path]  # No need to split

        print(f"🔀 Splitting {file_path} into parts...")

        parts = []
        base_name = os.path.splitext(os.path.basename(file_path))[0]
        ext = os.path.splitext(file_path)[1]
        part_num = 1

        with open(file_path, 'rb') as f:
            while True:
                chunk = f.read(CHUNK_SIZE)
                if not chunk:
                    break
                part_filename = f"{base_name}_part{part_num}{ext}"
                part_path = os.path.join(os.path.dirname(file_path), part_filename)
                with open(part_path, 'wb') as part_file:
                    part_file.write(chunk)
                parts.append(part_path)
                part_num += 1

        os.remove(file_path)  # Delete original file after splitting
        return parts

    def send_email_with_attachment(file_path, recipient_email):
        msg = EmailMessage()
        file_name = os.path.basename(file_path)

        msg['Subject'] = f'New MP3 File: {get_timestamp()}'
        msg['From'] = FROM_GMAIL
        msg['To'] = recipient_email
        msg.set_content(f'Here is your audio file: {file_name}')

        with open(file_path, 'rb') as f:
            file_data = f.read()

        msg.add_attachment(file_data, maintype='audio', subtype='mpeg', filename=file_name)

        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(FROM_GMAIL, ACTUAL_PASSWORD)  # App password
            smtp.send_message(msg)
            print(f" Sent {file_name} to {recipient_email}")

    def get_all_file_paths(folder_name):
        current_dir = os.path.dirname(os.path.abspath(__file__))
        folder_path = os.path.join(current_dir, folder_name)

        all_paths = []
        for filename in os.listdir(folder_path):
            full_path = os.path.join(folder_path, filename)
            if os.path.isfile(full_path):
                all_paths.append(full_path)

        return all_paths

    folderName = 'folderAudio'
    recipient_email = FROM_GMAIL

    all_paths = get_all_file_paths(folderName)
    for file_path in all_paths:
        parts = split_file(file_path)
        for part_path in parts:
            send_email_with_attachment(part_path, recipient_email)



def get_password():
    with open("password.txt","r") as f:
        password = f.read()
        return password
    
def get_from_gmail():
    with open("from_gmail.txt","r") as f:
        password = f.read()
        return password





def main():

    search_queries = [
        "fotboll",
        "pizza",
        "mcdonalds",

    ]


    get_audio_files(search_queries)

    if False:
        mail_audio()




if __name__ == '__main__':
    main()