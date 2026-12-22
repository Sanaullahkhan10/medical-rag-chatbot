# Downloads the newest MedlinePlus health topics file
import re
import zipfile

import requests

from config import settings


def find_latest_file():
    page = requests.get(settings.MEDLINEPLUS_PAGE, timeout=60)  # open the list page
    page.raise_for_status()                                     # stop on website error
    names = re.findall(r"mplus_topics_compressed_\d{4}-\d{2}-\d{2}\.zip", page.text)
    if not names:
        raise RuntimeError("No data file found on the MedlinePlus page")
    return max(names)                                           # latest date wins


def download():
    settings.RAW_DIR.mkdir(parents=True, exist_ok=True)         # make data/raw
    file_name = find_latest_file()
    print("Downloading", file_name)
    response = requests.get(settings.MEDLINEPLUS_BASE + file_name, timeout=300)
    response.raise_for_status()
    zip_path = settings.RAW_DIR / file_name
    zip_path.write_bytes(response.content)                      # save the zip
    with zipfile.ZipFile(zip_path) as archive:
        archive.extractall(settings.RAW_DIR)                    # unzip the XML


if __name__ == "__main__":
    download()
