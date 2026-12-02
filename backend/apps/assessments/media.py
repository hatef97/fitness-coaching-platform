"""Bounded, isolated normalization. Never log bytes or original filenames."""
from io import BytesIO
import subprocess
import sys
import threading

MAX_FILE_BYTES=10*1024*1024
MAX_IMAGE_PIXELS=12_000_000
PROCESSING_SECONDS=15
MEDIA_SIGNATURES={'image/png':(b'\x89PNG\r\n\x1a\n','PNG'),'image/jpeg':(b'\xff\xd8\xff','JPEG'),
    'application/pdf':(b'%PDF-','PDF')}
PROCESSOR=threading.BoundedSemaphore(1)


class InvalidAssessmentFile(Exception):
    def __init__(self):
        super().__init__('INVALID_ASSESSMENT_FILE')


class FileProcessorBusy(Exception):
    pass


def validate_file_bytes(content,*,media_type):
    if not isinstance(content,bytes) or not 0<len(content)<=MAX_FILE_BYTES or media_type not in MEDIA_SIGNATURES:
        raise InvalidAssessmentFile()
    if not PROCESSOR.acquire(blocking=False):raise FileProcessorBusy()
    try:
        result=subprocess.run([sys.executable,'-m','apps.assessments.media',media_type],input=content,
            stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=PROCESSING_SECONDS,check=False)
        if result.returncode or not 0<len(result.stdout)<=MAX_FILE_BYTES:raise InvalidAssessmentFile()
        return result.stdout
    except (OSError,subprocess.TimeoutExpired):
        raise InvalidAssessmentFile() from None
    finally:PROCESSOR.release()


def normalize(content,media_type):
    signature,format=MEDIA_SIGNATURES[media_type]
    if not content.startswith(signature):raise InvalidAssessmentFile()
    if format=='PDF':return normalize_pdf(content)
    from PIL import Image,ImageOps
    import warnings
    Image.MAX_IMAGE_PIXELS=MAX_IMAGE_PIXELS
    warnings.simplefilter('error',Image.DecompressionBombWarning)
    with Image.open(BytesIO(content)) as image:
        if image.format!=format or image.width*image.height>MAX_IMAGE_PIXELS or getattr(image,'n_frames',1)!=1:
            raise InvalidAssessmentFile()
        image.verify()
    with Image.open(BytesIO(content)) as image:
        image=ImageOps.exif_transpose(image)
        converted=image.convert('RGBA' if format=='PNG' and ('A' in image.getbands() or 'transparency' in image.info) else 'RGB')
        clean=Image.new(converted.mode,converted.size);clean.paste(converted)
        output=BytesIO();clean.save(output,format=format)
        return output.getvalue()


def normalize_pdf(content):
    import pikepdf
    forbidden={'/OpenAction','/AA','/A','/AcroForm','/XFA','/EmbeddedFiles','/JavaScript','/JS',
        '/RichMedia','/Launch','/SubmitForm','/ImportData','/AF','/EF'}
    with pikepdf.open(BytesIO(content),attempt_recovery=False) as pdf:
        if pdf.is_encrypted or not len(pdf.pages) or pdf.check_pdf_syntax():raise InvalidAssessmentFile()
        for value in pdf.objects:
            if isinstance(value,pikepdf.Dictionary):
                if forbidden.intersection(value.keys()) or value.get('/Type')==pikepdf.Name('/Filespec') or \
                        value.get('/Subtype') in [pikepdf.Name('/RichMedia'),pikepdf.Name('/Movie'),pikepdf.Name('/Sound'),pikepdf.Name('/Screen'),pikepdf.Name('/3D')]:
                    raise InvalidAssessmentFile()
                if '/Metadata' in value:del value['/Metadata']
        for key in list(pdf.docinfo.keys()):del pdf.docinfo[key]
        output=BytesIO();pdf.save(output)
        return output.getvalue()


def main():
    try:
        import resource
        resource.setrlimit(resource.RLIMIT_AS,(256*1024*1024,256*1024*1024))
        resource.setrlimit(resource.RLIMIT_CPU,(10,10))
        content=sys.stdin.buffer.read(MAX_FILE_BYTES+1)
        if not 0<len(content)<=MAX_FILE_BYTES:raise InvalidAssessmentFile()
        normalized=normalize(content,sys.argv[1])
        if not 0<len(normalized)<=MAX_FILE_BYTES:raise InvalidAssessmentFile()
        sys.stdout.buffer.write(normalized)
    except Exception:
        raise SystemExit(2) from None


if __name__=='__main__':main()
