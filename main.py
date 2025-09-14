import argparse
import json
import logging
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pandas as pd
from thefuzz import fuzz
from ytmusicapi import YTMusic

# --- Constants ---
DEFAULT_MIN_SCORE = 80
DEFAULT_DELAY = 1  # seconds
DEFAULT_RETRIES = 3
HEADERS_AUTH_FILE = "headers_auth.json"
LOG_FILE = "csv2ytm.log"
NOT_FOUND_CSV = "not_found.csv"

# --- Logging Setup ---
def setup_logging() -> logging.Logger:
    """Configures the logger to output to both console and a file."""
    logger = logging.getLogger(__name__)
    logger.setLevel(logging.INFO)

    # Prevent adding duplicate handlers
    if logger.hasHandlers():
        return logger

    # File handler
    file_handler = logging.FileHandler(LOG_FILE, mode='w')
    file_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_formatter = logging.Formatter('%(levelname)s: %(message)s')
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    return logger

logger = setup_logging()

# --- Core Functions ---
def initialize_ytmusic() -> Optional[YTMusic]:
    """Initializes the YTMusic API, prompting for setup if auth file is missing."""
    auth_file = Path(HEADERS_AUTH_FILE)
    if not auth_file.exists():
        logger.warning(f"{HEADERS_AUTH_FILE} not found.")
        setup_choice = input("Would you like to run the setup process to create it now? (y/n): ").lower()
        if setup_choice == 'y':
            try:
                logger.info("Please follow the instructions in your browser to authenticate.")
                YTMusic.setup(filepath=auth_file.as_posix())
            except Exception as e:
                logger.error(f"An error occurred during setup: {e}")
                return None
        else:
            logger.error("Authentication file is required to proceed. Exiting.")
            return None

    try:
        return YTMusic(auth_file.as_posix())
    except json.JSONDecodeError:
        logger.error(f"Error decoding {HEADERS_AUTH_FILE}. Make sure it is valid JSON.")
        return None
    except Exception as e:
        logger.error(f"Failed to initialize YTMusic API: {e}")
        return None

def autodetect_columns(df: pd.DataFrame) -> Tuple[Optional[str], Optional[str]]:
    """Attempts to find artist and title columns from a DataFrame."""
    artist_col, title_col = None, None
    possible_artist_cols = ['artist', 'artists', 'band', 'performer']
    possible_title_cols = ['title', 'track', 'song', 'name']

    for col in df.columns:
        col_lower = col.lower()
        if not artist_col and col_lower in possible_artist_cols:
            artist_col = col
        if not title_col and col_lower in possible_title_cols:
            title_col = col

    return artist_col, title_col

def search_song(
    ytmusic: YTMusic,
    artist: str,
    title: str,
    min_score: int,
    delay: int,
    retries: int
) -> Optional[str]:
    """Searches for a song on YouTube Music and returns the best match videoId."""
    query = f"{artist} - {title}"
    logger.info(f"Searching for: '{query}'")
    time.sleep(delay)

    for attempt in range(retries):
        try:
            search_results = ytmusic.search(query, filter='songs')
            if not search_results:
                logger.warning(f"No results found for '{query}'.")
                return None

            best_match = None
            highest_score = 0

            for item in search_results:
                result_title = item.get('title', '').lower()
                result_artists = [a['name'].lower() for a in item.get('artists', [])]
                
                # Simple check if both artist and title are in the search result
                if artist.lower() not in ' '.join(result_artists) or title.lower() not in result_title:
                    continue

                # Use fuzzy matching for a more robust comparison
                score = fuzz.token_set_ratio(query, f"{' '.join(result_artists)} - {result_title}")

                if score > highest_score:
                    highest_score = score
                    best_match = item

            if best_match and highest_score >= min_score:
                video_id = best_match['videoId']
                match_details = f"'{best_match['title']}' by {', '.join([a['name'] for a in best_match['artists']])}"
                logger.info(f"  -> Found match (Score: {highest_score}): {match_details} -> ID: {video_id}")
                return video_id
            else:
                logger.warning(f"No suitable match found for '{query}' with score >= {min_score}.")
                return None

        except Exception as e:
            logger.error(f"An error occurred during search for '{query}': {e}")
            if attempt < retries - 1:
                logger.info(f"Retrying... ({attempt + 1}/{retries})")
                time.sleep(delay * 2)
            else:
                logger.error(f"Failed to search for '{query}' after {retries} retries.")
                return None
    return None

# --- Main Execution ---
def main():
    """Main function to run the script."""
    parser = argparse.ArgumentParser(
        description="Create a YouTube Music playlist from a CSV file."
    )
    parser.add_argument("--artist-col", type=str, help="Name of the artist column.")
    parser.add_argument("--title-col", type=str, help="Name of the title column.")
    parser.add_argument(
        "--min-score", type=int, default=DEFAULT_MIN_SCORE,
        help=f"Minimum fuzzy match score (0-100). Default: {DEFAULT_MIN_SCORE}"
    )
    parser.add_argument(
        "--delay", type=float, default=DEFAULT_DELAY,
        help=f"Delay between requests in seconds. Default: {DEFAULT_DELAY}"
    )
    parser.add_argument(
        "--retries", type=int, default=DEFAULT_RETRIES,
        help=f"Number of retries for a failed request. Default: {DEFAULT_RETRIES}"
    )
    args = parser.parse_args()

    # --- 1. Initialization ---
    logger.info("--- Starting csv2ytm ---")
    ytmusic = initialize_ytmusic()
    if not ytmusic:
        sys.exit(1)

    # --- 2. Get User Input & Read CSV ---
    csv_file_path = input("Please enter the path to your CSV file: ")
    playlist_name = input("Please enter the name for the new playlist: ")

    csv_path = Path(csv_file_path.strip())
    if not csv_path.exists():
        logger.error(f"CSV file not found at: {csv_path}")
        sys.exit(1)

    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        logger.error(f"Failed to read CSV file: {e}")
        sys.exit(1)

    # --- 3. Determine Columns ---
    artist_col, title_col = args.artist_col, args.title_col
    if not artist_col or not title_col:
        auto_artist, auto_title = autodetect_columns(df)
        artist_col = artist_col or auto_artist
        title_col = title_col or auto_title

    if not artist_col or not title_col or artist_col not in df.columns or title_col not in df.columns:
        logger.error("Could not determine artist/title columns. Please specify with --artist-col and --title-col.")
        logger.error(f"Detected columns: Artist='{artist_col}', Title='{title_col}'. Available: {list(df.columns)}")
        sys.exit(1)
    
    logger.info(f"Using columns: Artist='{artist_col}', Title='{title_col}'")

    # --- 4. Process Songs ---
    found_video_ids = []
    not_found_tracks = []

    for index, row in df.iterrows():
        artist = str(row[artist_col])
        title = str(row[title_col])
        
        if pd.isna(artist) or pd.isna(title) or not artist.strip() or not title.strip():
            logger.warning(f"Skipping row {index + 1} due to missing artist/title.")
            continue

        video_id = search_song(ytmusic, artist, title, args.min_score, args.delay, args.retries)
        if video_id:
            found_video_ids.append(video_id)
        else:
            not_found_tracks.append({artist_col: artist, title_col: title})

    # --- 5. Create Playlist ---
    if not found_video_ids:
        logger.warning("No songs were found. Playlist will not be created.")
    else:
        try:
            playlist_id = ytmusic.create_playlist(
                title=playlist_name,
                description="Created with csv2ytm.",
                video_ids=found_video_ids
            )
            logger.info(f"Successfully created playlist '{playlist_name}' with {len(found_video_ids)} songs.")
            logger.info(f"Playlist URL: https://music.youtube.com/playlist?list={playlist_id}")
        except Exception as e:
            logger.error(f"Failed to create playlist: {e}")

    # --- 6. Save Not Found Tracks ---
    if not_found_tracks:
        not_found_df = pd.DataFrame(not_found_tracks)
        not_found_df.to_csv(NOT_FOUND_CSV, index=False)
        logger.info(f"{len(not_found_tracks)} songs could not be found. See {NOT_FOUND_CSV} for details.")

    logger.info("--- Script finished ---")

if __name__ == "__main__":
    main()
