import logging
import os
import tempfile
from pathlib import Path
from typing import List, Optional
import yt_dlp
import assemblyai as aai

from src.document_processing.doc_processor import DocumentChunk

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class YouTubeTranscriber:
    def __init__(self, assemblyai_api_key: str):
        self.assemblyai_api_key = assemblyai_api_key
        self.temp_dir = Path(tempfile.gettempdir()) / "youtube_transcriber"
        self.temp_dir.mkdir(exist_ok=True)
        
        aai.settings.api_key = assemblyai_api_key
        
        logger.info("YouTubeTranscriber initialized")
    
    def extract_video_id(self, url: str) -> Optional[str]:
        if "v=" in url:
            video_id = url.split("v=")[1].split("&")[0]
        elif "youtu.be/" in url:
            video_id = url.split("youtu.be/")[1].split("?")[0]
        else:
            video_id = None
        return video_id
    
    def download_audio(self, url: str) -> str:
        video_id = self.extract_video_id(url)
        if not video_id:
            raise ValueError("Could not extract video ID from URL")
        
        # Check for existing files with various extensions
        for ext in ['m4a', 'webm', 'mp4', 'opus']:
            existing_path = self.temp_dir / f"{video_id}.{ext}"
            if existing_path.exists():
                logger.info(f"Audio already exists: {existing_path}")
                return str(existing_path)
        
        logger.info(f"Downloading audio from: {url}")
        
        ydl_opts = {
            # Download audio-only format without requiring FFmpeg
            'format': 'bestaudio[ext=m4a]/bestaudio[ext=webm]/bestaudio',
            'outtmpl': str(self.temp_dir / '%(id)s.%(ext)s'),
            # No postprocessors - avoids FFmpeg requirement
            'quiet': True,
            'no_warnings': True,
            # Fix for 403 Forbidden errors
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-us,en;q=0.5',
                'Sec-Fetch-Mode': 'navigate',
            },
            'extractor_args': {'youtube': {'player_client': ['android', 'web']}},
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            error_code = ydl.download([url])
            
            if error_code != 0:
                raise Exception(f"yt-dlp download failed with error code: {error_code}")
        
        # Find the downloaded file (extension may vary)
        for ext in ['m4a', 'webm', 'mp4', 'opus']:
            audio_path = self.temp_dir / f"{video_id}.{ext}"
            if audio_path.exists():
                logger.info(f"Audio downloaded successfully: {audio_path}")
                return str(audio_path)
        
        raise FileNotFoundError(f"Expected audio file not found for video: {video_id}")
    
    def transcribe_youtube_video(
        self,
        url: str,
        cleanup_audio: bool = True
    ) -> List[DocumentChunk]:
        try:
            audio_path = self.download_audio(url)
            
            # Configure transcription with speaker diarization
            config = aai.TranscriptionConfig(
                speaker_labels=True,
                punctuate=True
            )
            
            logger.info("Starting transcription with speaker diarization...")
            transcriber = aai.Transcriber(config=config)
            transcript = transcriber.transcribe(audio_path)
            
            if transcript.status == aai.TranscriptStatus.error:
                raise Exception(f"Transcription failed: {transcript.error}")
            
            chunks = []
            video_id = self.extract_video_id(url)
            for i, utterance in enumerate(transcript.utterances):
                chunk = DocumentChunk(
                    content=f"Speaker {utterance.speaker}: {utterance.text}",
                    source_file=f"YouTube Video {video_id}",
                    source_type="youtube",
                    page_number=None,
                    chunk_index=i,
                    start_char=utterance.start,
                    end_char=utterance.end,
                    metadata={
                        'speaker': utterance.speaker,
                        'start_time': utterance.start,
                        'end_time': utterance.end,
                        'confidence': getattr(utterance, 'confidence', None),
                        'video_url': url,
                        'video_id': video_id
                    }
                )
                chunks.append(chunk)
            
            logger.info(f"Transcription completed: {len(chunks)} utterances")
            
            if cleanup_audio and os.path.exists(audio_path):
                os.unlink(audio_path)
                logger.info("Audio file cleaned up")
            
            return chunks
            
        except Exception as e:
            logger.error(f"Error transcribing YouTube video: {str(e)}")
            raise
    
    def cleanup_temp_files(self):
        try:
            if self.temp_dir.exists():
                for ext in ['m4a', 'webm', 'mp4', 'opus']:
                    for file in self.temp_dir.glob(f"*.{ext}"):
                        file.unlink()
                logger.info("Temporary files cleaned up")
        except Exception as e:
            logger.warning(f"Could not clean up temp files: {e}")


if __name__ == "__main__":
    import os
    
    api_key = os.getenv("ASSEMBLYAI_API_KEY")
    if not api_key:
        print("Please set ASSEMBLYAI_API_KEY environment variable")
        exit(1)
    
    transcriber = YouTubeTranscriber(api_key)
    
    try:
        test_url = "https://www.youtube.com/watch?v=D26sUZ6DHNQ"
        chunks = transcriber.transcribe_youtube_video(test_url)
        
        print(f"Transcribed {len(chunks)} utterances:")
        for chunk in chunks[:5]:
            print(f"  {chunk.content}")
        
    except Exception as e:
        print(f"Error: {e}")