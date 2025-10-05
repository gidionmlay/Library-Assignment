import requests
import os
from urllib.parse import urlparse

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

    # Get URL from user
    url = input("https://images.pexels.com/photos/249541/pexels-photo-249541.jpeg?cs=srgb&dl=pexels-john-tekeridis-21837-249541.jpg&fm=jpg&_gl=1*ossqiv*_ga*MTM2OTk5NjA1My4xNzQzMjkzMTYy*_ga_8JE65Q40S6*czE3NTk2OTY2MTYkbzIzJGcxJHQxNzU5Njk2NzA4JGo1OSRsMCRoMA..: ")

    try:
        # Create directory if it doesn't exist
        os.makedirs("Fetched_Images", exist_ok=True)

        # Fetch the image
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # Raise exception for bad status codes

        # Extract filename from URL or generate one
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)

        if not filename:
            filename = "downloaded_image.jpg"

        # Save the image
        filepath = os.path.join("Fetched_Images", filename)

        with open(filepath, 'wb') as f:
            f.write(response.content)

        print(f"✓ Successfully fetched: {filename}")
        print(f"✓ Image saved to {filepath}")
        print("\nConnection strengthened. Community enriched.")

    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error: {e}")
    except Exception as e:
        print(f"✗ An error occurred: {e}")

if __name__ == "__main__":
    main()
