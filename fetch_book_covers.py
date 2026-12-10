
import os
import django
import json
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from difflib import SequenceMatcher
from django.core.files.base import ContentFile
from django.utils.text import slugify

from django.db.models import Q

# Connect to Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from library.models import Book


def search_book_cover(title, author):

    params = urlencode({
        "title": title,
        "limit": 20
    })

    url = "https://openlibrary.org/search.json?" + params

    request = Request(
        url,
        headers={"User-Agent": "MyLibrary/1.0"}
    )

    try:
        with urlopen(request, timeout=20) as response:
            data = json.load(response)

        # Prepare database author names
        expected_authors = [
            name.strip().lower()
            for name in author.replace(" and ", ",").split(",")
        ]

        for item in data.get("docs", []):

            result_title = item.get("title", "")
            result_authors = item.get("author_name", [])
            cover_id = item.get("cover_i")

            # Check title similarity
            title_match = (
                title.lower() in result_title.lower()
                or SequenceMatcher(
                    None,
                    title.lower(),
                    result_title.lower()
                ).ratio() >= 0.85
            )

            # Check whether at least one author matches
            author_match = any(
                expected == result_author.lower()
                or expected in result_author.lower()
                or result_author.lower() in expected
                for expected in expected_authors
                for result_author in result_authors
            )

            if title_match and author_match and cover_id:

                return {
                    "title": result_title,
                    "authors": result_authors,
                    "cover_id": cover_id
                }

        return None

    except Exception as error:
        print("Search error:", error)
        return None


def download_cover(book, cover_id):

    url = f"https://covers.openlibrary.org/b/id/{cover_id}-M.jpg"

    request = Request(
        url,
        headers={"User-Agent": "MyLibrary/1.0"}
    )

    try:
        with urlopen(request, timeout=20) as response:
            image_data = response.read()
            content_type = response.headers.get("Content-Type", "")

        if not content_type.startswith("image/") or len(image_data) < 1000:
            print("Invalid or unavailable image.")
            return False

        filename = f"book_{book.id}_{slugify(book.title)}.jpg"

        book.cover_image.save(
            filename,
            ContentFile(image_data),
            save=True
        )

        return True

    except Exception as error:
        print("Download error:", error)
        return False


# TEST: Process only the first 5 eligible books
books = Book.objects.exclude(
    title__in=[
        "Cry with Emotions",
        "testing",
        "King of the jungle"
    ]
).filter(
    Q(cover_image__isnull=True) | Q(cover_image="")
).order_by("id")

downloaded = 0
skipped = 0

for book in books:

    print("\nProcessing:", book.title, "|", book.author)

    match = search_book_cover(book.title, book.author)

    if match:
        print("Match:", match["title"], "|", match["authors"])

        success = download_cover(book, match["cover_id"])

        if success:
            print("SUCCESS: Cover downloaded and saved!")
            downloaded += 1
        else:
            print("FAILED: Could not save cover.")
            skipped += 1

    else:
        print("SKIPPED: No confident match found.")
        skipped += 1

    time.sleep(1)

print("\n---------- FINAL SUMMARY ----------")
print("Downloaded:", downloaded)
print("Skipped:", skipped)
print("Processing completed!")
print("\nTEST RESULT:")
print(search_book_cover("The One Thing", "Gary Keller"))
book = Book.objects.get(title="The One Thing")

match = search_book_cover(book.title, book.author)

if match:
    print("Cover ID:", match["cover_id"])

    success = download_cover(book, match["cover_id"])

    print("Download successful:", success)
else:
    print("No match found.")



print("\nTESTING MAGIC OF THINKING BIG:")
print(search_book_cover("The Magic of Thinking Big", "David J. Schwartz"))