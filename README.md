# CS252 Course Downloader

A Python tool that recursively downloads all files from the CS252 course website and mirrors the directory structure locally.

## Network Requirements

**⚠️ The course website only works on the SJSU network.**

If you're off-campus, you must connect to the SJSU VPN first:
- [SJSU VPN Setup Guide (Windows)](https://www.sjsu.edu/it/docs/connectivity/SJSU-VPN-Guide-Win.pdf)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python downloader.py [output_folder]
```

Default output folder is `cs252_files` if not specified.

## Example

```bash
python downloader.py
```

This will download all course materials to the `cs252_files` folder.

## Features

- Recursively downloads all files and subdirectories
- Skips files that are already downloaded
- Recreates the website's folder structure locally
