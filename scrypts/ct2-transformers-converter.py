import os
import subprocess


def main():
    output_dir = "models/m2m100_418M_ct2"
    if os.path.exists(output_dir):
        print("Model m2m100_418M_ct2 exists")
        return
    commands = [
        "uv" "run" "ct2-transformers-converter"
        "--model" "facebook/m2m100_418M"
        "--quantization" "int8" \
        "--output_dir" "models/m2m100_418M_ct2"
    ]
    try:
        subprocess.run(commands, check=True)
        print("Model m2m100_418M_ct2 save")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
