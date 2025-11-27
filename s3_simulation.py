import os

def upload_to_s3(data_file: str, simulate: bool = True) -> str:
    """
    Simulates or performs uploading a file to AWS S3.

    Args:
        data_file (str): Local file path
        simulate (bool): If True, does NOT upload, only simulates. If False and credentials exist, upload works.

    Returns:
        str: Upload result message
    """
    if not data_file:
        raise ValueError("File path cannot be empty")

    if not os.path.exists(data_file):
        raise FileNotFoundError(f"File not found: {data_file}")

    if not os.path.isfile(data_file):
        raise ValueError(f"Path is not a valid file: {data_file}")

    filename = os.path.basename(data_file)
    bucket_name = "test-bucket"  # bucket name

    if simulate:
        # simulation
        print(f"[SIMULATION MODE] Skipping real upload to AWS")
    else:
        import boto3
        try:
            s3_client = boto3.client("s3", aws_access_key_id="...", aws_secret_access_key="...")
            s3_client.upload_file(data_file, bucket_name, filename)
            return f"File {filename} successfully uploaded to S3://{bucket_name}/{filename} (REAL UPLOAD)"
        except Exception as e:
            raise RuntimeError(f"Real upload failed: {e}")

    return f"File {filename} 'uploaded' to S3://{bucket_name}/{filename} (simulation mode)"


if __name__ == "__main__":
    file_path = "processed_output.csv"  
    print(upload_to_s3(file_path, simulate=True))
