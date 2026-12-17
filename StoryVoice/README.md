
# StoryVoice 🎙️

**Every story deserves to be heard.**

StoryVoice is a cloud-based text-to-speech application that converts written stories into audio. Users can enter a story, select a language, generate speech, listen to the audio, and download it as an MP3 file.

## ✨ Features

- Enter a story title and story text.
- Select an audio language.
- Generate speech using Amazon Polly.
- Listen to generated audio in the browser.
- Download the generated audio as an MP3 file.
- Store stories and their metadata in Amazon DynamoDB.
- Store generated audio files in Amazon S3.

## 🏗️ AWS Architecture

StoryVoice uses the following AWS services:

| AWS Service | Purpose |
|---|---|
| Amazon S3 | Hosts the frontend website and stores generated audio |
| Amazon API Gateway | Exposes REST-style HTTP API endpoints |
| AWS Lambda | Handles application logic and API requests |
| Amazon DynamoDB | Stores story information and audio status |
| Amazon Polly | Converts text into speech |
| AWS IAM | Manages permissions between AWS services |

## 🔄 Application Workflow

1. The user enters a story and selects a language.
2. The frontend sends the story to API Gateway.
3. AWS Lambda saves the story in DynamoDB.
4. Lambda sends the story text to Amazon Polly.
5. Amazon Polly generates an MP3 audio file.
6. Lambda stores the MP3 in a private S3 bucket.
7. Lambda generates a temporary presigned URL.
8. The frontend uses the URL to play and download the audio.

## 🛠️ Technologies Used

- HTML
- CSS
- JavaScript
- Python
- AWS Lambda
- Amazon API Gateway
- Amazon DynamoDB
- Amazon S3
- Amazon Polly
- AWS IAM

## 📁 Project Structure

```text
StoryVoice/
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── lambda/
│   └── lambda_function.py
├── .gitignore
└── README.md
```

## 🚀 Running Locally

1. Clone this repository.
2. Open the project in VS Code.
3. Open `frontend/script.js`.
4. Configure `API_URL` with your own API Gateway endpoint.
5. Run the frontend using a local development server, such as the VS Code Live Server extension.

The backend requires the AWS resources and permissions described above.

## 🔐 Security

- IAM permissions are used to control access to AWS resources.
- Generated audio is stored in a private S3 bucket.
- Presigned URLs provide temporary access to generated audio.
- AWS credentials and secrets should never be committed to GitHub.

## 👩‍💻 Author

Created as a hands-on AWS cloud portfolio project.
