from io import BytesIO

from PIL import Image


def test_normalized_png_preserves_pixels_but_removes_untrusted_image_metadata():
    from PIL.PngImagePlugin import PngInfo
    from apps.assessments.media import validate_file_bytes
    output=BytesIO();metadata=PngInfo();metadata.add_text('Description','Synthetic private metadata')
    Image.new('RGB',(16,16),(40,120,80)).save(output,format='PNG',pnginfo=metadata)
    processed=validate_file_bytes(output.getvalue(),media_type='image/png')
    with Image.open(BytesIO(processed)) as image:
        assert image.size==(16,16) and image.getpixel((0,0))==(40,120,80)
        assert not image.info.get('Description') and not image.getexif()


def test_normalized_jpeg_removes_exif_and_rejects_mismatched_magic_or_truncated_images():
    import pytest
    from apps.assessments.media import validate_file_bytes,InvalidAssessmentFile
    output=BytesIO();image=Image.new('RGB',(16,16),(40,120,80));exif=image.getexif()
    exif[270]='Synthetic private camera description';image.save(output,format='JPEG',exif=exif)
    processed=validate_file_bytes(output.getvalue(),media_type='image/jpeg')
    with Image.open(BytesIO(processed)) as image:
        assert image.format=='JPEG' and image.size==(16,16) and not image.getexif()
    for content,kind in [(output.getvalue(),'image/png'),(b'<svg/>','image/png'),(b'\x89PNG\r\n\x1a\ntruncated','image/png')]:
        with pytest.raises(InvalidAssessmentFile):validate_file_bytes(content,media_type=kind)


def test_static_pdf_is_rewritten_but_encrypted_or_action_bearing_pdf_is_rejected():
    import pikepdf
    import pytest
    from apps.assessments.media import validate_file_bytes,InvalidAssessmentFile
    with pikepdf.Pdf.new() as pdf:
        pdf.add_blank_page(page_size=(72,72));pdf.docinfo['/Author']='Synthetic private author'
        output=BytesIO();pdf.save(output)
        processed=validate_file_bytes(output.getvalue(),media_type='application/pdf')
        with pikepdf.open(BytesIO(processed)) as clean:
            assert len(clean.pages)==1 and '/Author' not in clean.docinfo
        pdf.Root.OpenAction=pikepdf.Array([pdf.pages[0].obj,pikepdf.Name('/Fit')])
        action=BytesIO();pdf.save(action)
        with pytest.raises(InvalidAssessmentFile):validate_file_bytes(action.getvalue(),media_type='application/pdf')
        del pdf.Root['/OpenAction']
        encrypted=BytesIO();pdf.save(encrypted,encryption=pikepdf.Encryption(owner='synthetic-owner',user='synthetic-user'))
        with pytest.raises(InvalidAssessmentFile):validate_file_bytes(encrypted.getvalue(),media_type='application/pdf')
    for data in [b'%PDF-1.7\ntruncated',b'<html>sample</html>']:
        with pytest.raises(InvalidAssessmentFile):validate_file_bytes(data,media_type='application/pdf')


def test_advertised_pixel_boundary_accepts_static_rgba_and_rejects_larger_images():
    import pytest
    from apps.assessments.media import validate_file_bytes,InvalidAssessmentFile
    for size,accepted in [((4000,3000),True),((4000,3001),False)]:
        output=BytesIO()
        with Image.new('RGBA',size,(40,120,80,128)) as image:image.save(output,format='PNG')
        if not accepted:
            with pytest.raises(InvalidAssessmentFile):validate_file_bytes(output.getvalue(),media_type='image/png')
        else:
            normalized=validate_file_bytes(output.getvalue(),media_type='image/png')
            with Image.open(BytesIO(normalized)) as image:
                assert image.size==size and image.getpixel((0,0))==(40,120,80,128)


def exact_static_pdf(size):
    """Canonical non-identifying static PDF fixture with an exact byte size."""
    import pikepdf
    with pikepdf.Pdf.new() as pdf:
        pdf.add_blank_page(page_size=(72,72))
        _=pdf.docinfo  # Keep an explicitly empty document-info object.
        padding=size-1024
        for _ in range(4):
            pdf.Root.SyntheticPadding=pikepdf.String('s'*padding)
            output=BytesIO();pdf.save(output,compress_streams=False);content=output.getvalue()
            if len(content)==size:return content
            padding+=size-len(content)
    raise AssertionError('Could not prepare exact-size static PDF fixture')


def test_exact_ten_mib_processed_pdf_is_allowed_and_one_byte_more_is_rejected():
    import pytest
    from apps.assessments.media import validate_file_bytes,InvalidAssessmentFile
    content=exact_static_pdf(10485760)
    processed=validate_file_bytes(content,media_type='application/pdf')
    assert len(processed)==10485760
    with pytest.raises(InvalidAssessmentFile):
        validate_file_bytes(exact_static_pdf(10485761),media_type='application/pdf')


def compact_static_pdf(canonical_size):
    """Valid ASCII PDF without its optional binary comment; rewrite adds it.

    Repair only this generated fixture's xref offsets. No actions, embedded
    content, malformed structures or vulnerability payloads are introduced.
    """
    import re
    content=exact_static_pdf(canonical_size)
    header,comment,rest=content.split(b'\n',2)
    assert comment.startswith(b'%')
    removed=len(comment)+1
    compact=header+b'\n'+rest
    compact=re.sub(rb'(?m)^(\d{10})( 00000 n )$',
        lambda match:f'{int(match[1])-removed:010d}'.encode()+match[2],compact)
    compact=re.sub(rb'(\nstartxref\n)(\d+)',
        lambda match:match[1]+str(int(match[2])-removed).encode(),compact)
    return compact


def test_valid_input_below_ten_mib_cannot_expand_to_one_byte_above_processed_limit():
    import pikepdf
    import pytest
    from apps.assessments.media import validate_file_bytes,InvalidAssessmentFile
    compact=compact_static_pdf(10485761)
    assert len(compact)<10485760
    with pikepdf.open(BytesIO(compact),attempt_recovery=False) as document:
        assert document.check_pdf_syntax()==[]
        canonical=BytesIO();document.save(canonical,compress_streams=False)
        assert len(canonical.getvalue())==10485761
    with pytest.raises(InvalidAssessmentFile):validate_file_bytes(compact,media_type='application/pdf')
