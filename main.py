import os

from atproto import Client
from dotenv import load_dotenv

load_dotenv()

client = Client()
profile = client.login(os.getenv("USER"), os.getenv("PASSWORD"))
res = client.app.bsky.feed.search_posts(
    params={
        "q": "I’m sharing a Palestinian account every day",
        "author": "mommunism.bsky.social",
        "limit": 50,
        "sort": "newest",
    }
)

posts = res["posts"]

posts_data = []
for p in posts:
    post_data = {}
    print("=" * 50)
    print("POST INFORMATION:")
    print("=" * 50)

    # 1. Extract the text
    text = p.record.text if hasattr(p.record, "text") else None
    print(f"Text: {text}")
    post_data["text"] = text
    print()

    # 2. Extract URL from external embed if exists
    external_url = None
    if hasattr(p.record, "embed") and p.record.embed:
        if hasattr(p.record.embed, "media") and hasattr(
            p.record.embed.media, "external"
        ):
            external_url = p.record.embed.media.external.uri
    print(f"External URL: {external_url}")
    print()
    post_data["external_url"] = external_url

    # 3. Extract image URL
    image_url = None
    # Check for images in the main embed
    if hasattr(p, "embed") and p.embed:
        # Check for external thumbnail
        if (
            hasattr(p.embed, "media")
            and hasattr(p.embed.media, "external")
            and hasattr(p.embed.media.external, "thumb")
        ):
            image_url = p.embed.media.external.thumb
        # Check for embedded record with images
        elif hasattr(p.embed, "record") and hasattr(p.embed.record, "embeds"):
            for embed in p.embed.record.embeds:
                if hasattr(embed, "images") and embed.images:
                    # Use the fullsize image URL
                    image_url = embed.images[0].fullsize
                    break
    print(f"Image URL: {image_url}")
    post_data["image_url"] = image_url
    print()

    # 4. Extract post date
    post_date = p.record.created_at if hasattr(p.record, "created_at") else None
    print(f"Post Date: {post_date}")
    post_data["post_date"] = post_date
    print()

    # 5. Generate Bluesky post URL
    bsky_post_url = None
    if hasattr(p, "author") and hasattr(p.author, "handle") and hasattr(p, "uri"):
        # Extract the post ID from the URI (last part after the last '/')
        post_id = p.uri.split("/")[-1]
        bsky_post_url = f"https://bsky.app/profile/{p.author.handle}/post/{post_id}"
    print(f"Bluesky Post URL: {bsky_post_url}")
    post_data["bsky_post_url"] = bsky_post_url
    posts_data.append(post_data)
    print()

    post_data["name"] = text.split(".")[0].split(" ")[-1]

    print("=" * 50)

with open("posts_data.json", "w", encoding="utf-8") as f:
    import json

    json.dump(posts_data, f, ensure_ascii=False, indent=4)

with open("posts_data.csv", "w", encoding="utf-8") as f:
    import csv

    writer = csv.DictWriter(f, fieldnames=posts_data[0].keys())
    writer.writeheader()
    writer.writerows(posts_data)
