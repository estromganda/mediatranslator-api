import httpx

api_bas_url = "http://localhost:8000/api" 
def teste():
    client = httpx.Client(
        base_url=api_bas_url,
        headers= None,
        timeout=httpx.Timeout(60.0, connect=15.0),
    )
    client.post("/translate")




if __name__ == "__main__":
    teste()