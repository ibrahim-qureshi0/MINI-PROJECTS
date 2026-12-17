
import json
import uuid
import boto3
import os
from datetime import datetime, timezone
from decimal import Decimal

# AWS resources
REGION = "ap-southeast-2"
BUCKET_NAME = "storyvoice-audio-2026"

dynamodb = boto3.resource("dynamodb", region_name=REGION)
table = dynamodb.Table("StoryVoiceStories")

polly = boto3.client("polly", region_name=REGION)
s3 = boto3.client("s3", region_name=REGION)

# Supported language and voice combinations
VOICES = {
    "en": "Joanna",
    "hi": "Aditi",
    "es": "Lucia",
    "fr": "Lea",
    "de": "Vicki"
}


def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type",
            "Access-Control-Allow-Methods": "GET,POST,OPTIONS"
        },
        "body": json.dumps(body, default=str)
    }


def lambda_handler(event, context):
    method = (
        event.get("requestContext", {})
        .get("http", {})
        .get("method")
        or event.get("httpMethod", "")
    )

    path = event.get("rawPath", event.get("path", ""))
    path_parameters = event.get("pathParameters") or {}
    story_id = path_parameters.get("storyId")

    # Fallback if API Gateway does not provide pathParameters
    if not story_id:
        parts = path.strip("/").split("/")
        if len(parts) >= 2 and parts[0] == "stories":
            story_id = parts[1]

    is_audio_route = path.endswith("/audio")

    if method == "OPTIONS":
        return response(200, {"message": "CORS OK"})

    # Save a new story
    if method == "POST" and path.rstrip("/") == "/stories":
        try:
            body = json.loads(event.get("body") or "{}")

            title = body.get("title", "").strip()
            teacher = body.get("teacher", "").strip()
            language = body.get("language", "").strip()
            story = body.get("story", "").strip()

            if not all([title, language, story]):
                return response(400, {
                    "error": "Title, language and story are required"
                })

            if len(story) > 2500:
                return response(400, {
                    "error": "Story must be 2500 characters or fewer"
                })

            if language not in VOICES:
                return response(400, {
                    "error": "Unsupported language"
                })

            new_story_id = str(uuid.uuid4())

            item = {
                "storyId": new_story_id,
                "title": title,
                "teacher": teacher,
                "language": language,
                "story": story,
                "createdAt": datetime.now(timezone.utc).isoformat(),
                "audioStatus": "Not generated"
            }

            table.put_item(Item=item)

            return response(201, {
                "message": "Story saved successfully",
                "storyId": new_story_id,
                "story": item
            })

        except Exception as error:
            print("Error saving story:", str(error))
            return response(500, {"error": "Could not save story"})

    # List stories
    if method == "GET" and path.rstrip("/") == "/stories":
        try:
            result = table.scan()
            stories = result.get("Items", [])
            return response(200, {"stories": stories})

        except Exception as error:
            print("Error retrieving stories:", str(error))
            return response(500, {
                "error": "Could not retrieve stories"
            })

    # Generate audio for a story
    if method == "POST" and is_audio_route:
        try:
            if not story_id:
                return response(400, {"error": "Story ID is required"})

            result = table.get_item(Key={"storyId": story_id})
            item = result.get("Item")

            if not item:
                return response(404, {"error": "Story not found"})

            language = item.get("language")
            voice_id = VOICES.get(language)

            if not voice_id:
                return response(400, {
                    "error": "Unsupported language"
                })

            story_text = item.get("story", "").strip()

            if not story_text:
                return response(400, {"error": "Story text is empty"})

            # Generate MP3 using Amazon Polly
            audio_result = polly.synthesize_speech(
                Text=story_text,
                OutputFormat="mp3",
                VoiceId=voice_id,
                Engine="standard"
            )

            audio_data = audio_result["AudioStream"].read()

            # Save MP3 in the private S3 bucket
            audio_key = f"audio/{story_id}.mp3"

            s3.put_object(
                Bucket=BUCKET_NAME,
                Key=audio_key,
                Body=audio_data,
                ContentType="audio/mpeg"
            )

            # Update the story record
            table.update_item(
                Key={"storyId": story_id},
                UpdateExpression="SET audioStatus = :status, audioKey = :key",
                ExpressionAttributeValues={
                    ":status": "READY",
                    ":key": audio_key
                }
            )

            return response(200, {
                "message": "Audio generated successfully",
                "audioStatus": "READY"
            })

        except Exception as error:
            print("Error generating audio:", str(error))
            return response(500, {
                "error": "Audio generation failed. Check the Lambda logs."
            })

    # Get a temporary playback/download URL
    if method == "GET" and is_audio_route:
        try:
            if not story_id:
                return response(400, {"error": "Story ID is required"})

            result = table.get_item(Key={"storyId": story_id})
            item = result.get("Item")

            if not item:
                return response(404, {"error": "Story not found"})

            audio_key = item.get("audioKey")

            if item.get("audioStatus") != "READY" or not audio_key:
                return response(404, {
                    "error": "Audio has not been generated yet"
                })

            audio_url = s3.generate_presigned_url(
                "get_object",
                Params={
                    "Bucket": BUCKET_NAME,
                    "Key": audio_key
                },
                ExpiresIn=3600
            )

            return response(200, {"audioUrl": audio_url})

        except Exception as error:
            print("Error retrieving audio URL:", str(error))
            return response(500, {
                "error": "Could not retrieve audio"
            })

    return response(404, {"error": "Route not found"})
