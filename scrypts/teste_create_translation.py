import httpx
import mimetypes

api_bas_url = "http://localhost:8000/api" 
def teste():
    client = httpx.Client(
        base_url=api_bas_url,
        headers= None,
        timeout=httpx.Timeout(60.0, connect=15.0),
    )
    file_name = "tests/assets/video.mp4"
    source_lang = "fr"
    target_lang = "en"
    mime_type = (
        mimetypes.guess_type(file_name)[0]
        or "application/octet-stream"
    )
    print(f"Mime_type: {mime_type}")
    with open(file_name, "rb") as f:
        respone = client.post(
            "/translate", 
            files={"source_file": ("video.mp4", f, mime_type)},
            data = {
                "source_lang": source_lang,
                "target_lang": target_lang
            }
        )
        client.close()
        print(f"Response: {respone.status_code}")
        print(f"Response Text: {respone.text}\n\n")
        # print(f"Response: {respone.json()}\n\n")
        
if __name__ == "__main__":
    teste()