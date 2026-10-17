import os
import shutil
import subprocess
import tempfile

from django.core.files import File
from django.core.files.storage import default_storage


DEMO_DURATION = 60


def create_movie_demo(download_link):
    """
    Create a browser-compatible 60-second demo from the uploaded
    full movie file and save it into Movie.demo_file.
    """

    movie = download_link.movie

    if not download_link.video_file:
        raise ValueError(
            "No uploaded video file was found for this Download Link."
        )

    if not movie:
        raise ValueError("This video is not connected to a movie.")

    ffmpeg_path = shutil.which("ffmpeg")

    if not ffmpeg_path:
        raise RuntimeError(
            "FFmpeg was not found on the server. "
            "Please install FFmpeg and make sure it is available in PATH."
        )

    input_path = download_link.video_file.path

    if not os.path.exists(input_path):
        raise FileNotFoundError(
            "The uploaded video file could not be found on the server."
        )

    temp_dir = tempfile.mkdtemp(prefix="oxygen_demo_")
    output_path = os.path.join(temp_dir, "demo.mp4")

    try:
        command = [
            ffmpeg_path,
            "-y",
            "-ss", "0",
            "-i", input_path,
            "-t", str(DEMO_DURATION),

            # Browser-compatible video
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "23",

            # Browser-compatible audio
            "-c:a", "aac",
            "-b:a", "128k",

            # Better MP4 streaming
            "-movflags", "+faststart",

            output_path,
        ]

        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
        )

        if result.returncode != 0:
            raise RuntimeError(
                "FFmpeg failed to create the demo.\n\n"
                + result.stderr[-4000:]
            )

        if not os.path.exists(output_path):
            raise RuntimeError(
                "FFmpeg finished, but the demo file was not created."
            )

        # Remove the previous demo only after the new one
        # has been successfully generated.
        if movie.demo_file:
            movie.demo_file.delete(save=False)

        demo_filename = (
            f"movies/demos/{movie.slug}-demo.mp4"
        )

        with open(output_path, "rb") as demo_file:
            movie.demo_file.save(
                demo_filename,
                File(demo_file),
                save=True,
            )

        return movie.demo_file

    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

        