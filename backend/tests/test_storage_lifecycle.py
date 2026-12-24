import io

from app.storage import PrivateFilesystemStorage, S3PrivateDocumentStorage


def test_filesystem_storage_promotes_only_quarantine_objects(tmp_path):
    storage = PrivateFilesystemStorage(tmp_path / "private")
    saved = storage.put(io.BytesIO(b"%PDF-test"), max_bytes=1024)

    assert saved.object_key.startswith("quarantine/")
    clean_key = storage.promote(saved.object_key)

    assert clean_key.startswith("clean/")
    assert storage.open(clean_key).read() == b"%PDF-test"
    assert not (tmp_path / "private" / saved.object_key).exists()


class FakeBody(io.BytesIO):
    pass


class FakeS3:
    def __init__(self):
        self.objects = {}
        self.copies = []
        self.deletes = []

    def put_object(self, **kwargs):
        self.objects[kwargs["Key"]] = kwargs["Body"].read()

    def get_object(self, *, Bucket, Key):
        return {"Body": FakeBody(self.objects[Key])}

    def copy_object(self, **kwargs):
        source_key = kwargs["CopySource"]["Key"]
        self.copies.append(kwargs)
        self.objects[kwargs["Key"]] = self.objects[source_key]

    def delete_object(self, *, Bucket, Key):
        self.deletes.append(Key)
        self.objects.pop(Key, None)


def test_s3_storage_promotes_after_copy_and_deletes_quarantine():
    client = FakeS3()
    storage = S3PrivateDocumentStorage(bucket="ot-union-private", client=client)
    saved = storage.put(io.BytesIO(b"%PDF-private"), max_bytes=1024)

    assert storage.open(saved.object_key).read() == b"%PDF-private"
    clean_key = storage.promote(saved.object_key)

    assert clean_key.startswith("clean/")
    assert client.objects[clean_key] == b"%PDF-private"
    assert saved.object_key not in client.objects
    assert client.deletes == [saved.object_key]
    assert client.copies[0]["ServerSideEncryption"] == "AES256"
    assert client.copies[0]["MetadataDirective"] == "COPY"
