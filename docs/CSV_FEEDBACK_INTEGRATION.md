# CSV Batch Processing and User Feedback Integration

This document describes the CSV batch processing and user feedback integration features added to RailGuardQL.

## Overview

Two new features have been integrated into the framework:

1. **CSV Batch Processing**: Upload CSV files and process each row through the RailGuardQL framework
2. **User Feedback Integration**: Store and retrieve user feedback to inform processing decisions

## Features

### 1. CSV Batch Processing

Upload CSV spreadsheets and process them asynchronously through the framework.

#### Endpoints

- **POST /api/v1/csv/upload**: Upload a CSV file for batch processing
  - Parameters:
    - `file`: CSV file (multipart/form-data)
    - `include_user_feedback`: boolean (optional, default: false) - Whether to include historical user feedback in processing
  - Returns: Batch job details with job ID

- **GET /api/v1/csv/jobs**: List all CSV batch jobs
  - Query params: `limit`, `offset`, `user_id` (admin only)
  - Returns: List of batch jobs

- **GET /api/v1/csv/jobs/{job_id}**: Get batch job details and results
  - Returns: Complete job status, results, and any errors

#### CSV Format

The CSV file should have columns representing the input parameters for your framework. Each row will be processed individually through the RailGuardQL pipeline.

#### Batch Job Status

Jobs progress through these statuses:
- `PENDING`: Job created, waiting to start
- `PROCESSING`: Currently processing rows
- `COMPLETED`: All rows processed successfully
- `PARTIAL`: Some rows succeeded, some failed
- `FAILED`: All rows failed or processing error

### 2. User Feedback Integration

Store and retrieve user feedback to improve processing decisions.

#### Endpoints

- **POST /api/v1/feedback/**: Create new feedback
  - Body:
    ```json
    {
      "feedback_type": "suggestion|correction|rating",
      "content": "Feedback text",
      "extra_data": {}  // Optional metadata
    }
    ```

- **GET /api/v1/feedback/**: List user feedback
  - Query params: `limit`, `offset`, `user_id` (admin only), `feedback_type`
  - Returns: List of feedback items

- **GET /api/v1/feedback/{feedback_id}**: Get specific feedback

- **POST /api/v1/feedback/sync**: Sync feedback from external API
  - This endpoint pulls feedback from the placeholder API
  - **TODO**: Replace the placeholder URL in `FeedbackService.FEEDBACK_API_URL` with your actual API endpoint

- **GET /api/v1/feedback/context/recent**: Get recent feedback for processing context
  - Returns recent feedback that can inform batch processing decisions

## Database Models

### UserFeedback
- `id`: UUID (primary key)
- `user_id`: UUID (foreign key to users)
- `feedback_type`: String (e.g., 'suggestion', 'correction', 'rating')
- `content`: Text (feedback content)
- `extra_data`: JSON (additional metadata)
- `created_at`, `updated_at`: Timestamps

### CSVBatchJob
- `id`: UUID (primary key)
- `user_id`: UUID (foreign key to users)
- `filename`: String
- `status`: Enum (PENDING, PROCESSING, COMPLETED, FAILED, PARTIAL)
- `total_rows`, `processed_rows`, `successful_rows`, `failed_rows`: Integer
- `results`: JSON (array of results for each row)
- `error_log`: Text (error messages)
- `created_at`, `updated_at`: Timestamps

## Migration

To apply the database changes:

```bash
cd backend
source venv/bin/activate
alembic upgrade head
```

## Integration Points

### CSV Processing with Framework

The `CSVProcessorService.process_row_with_framework()` method is a placeholder that should be integrated with your actual RailGuardQL processing logic. Currently located at:

`backend/app/services/csv_processor.py:77`

This method should:
1. Extract parameters from the CSV row
2. Apply user feedback context if requested
3. Run through the ChainPoll/RailGuardQL framework
4. Return processed results

### User Feedback API Integration

The `FeedbackService.fetch_feedback_from_api()` method uses a placeholder API URL. Replace the URL at:

`backend/app/services/feedback_service.py:18`

Change `FEEDBACK_API_URL` to your actual feedback API endpoint.

### Celery Task Integration

For production use, integrate with Celery for async processing. See comments in:

`backend/app/tasks/csv_tasks.py`

Uncomment and configure the Celery decorator and broker connection.

## Usage Examples

### Upload CSV for Batch Processing

```bash
curl -X POST "http://localhost:8000/api/v1/csv/upload" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@data.csv" \
  -F "include_user_feedback=true"
```

### Create User Feedback

```bash
curl -X POST "http://localhost:8000/api/v1/feedback/" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "feedback_type": "suggestion",
    "content": "Consider optimizing the query generation for better performance",
    "extra_data": {"source": "manual", "priority": "high"}
  }'
```

### Check Batch Job Status

```bash
curl -X GET "http://localhost:8000/api/v1/csv/jobs/{job_id}" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Sync External Feedback

```bash
curl -X POST "http://localhost:8000/api/v1/feedback/sync" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Next Steps

1. **Integrate Framework Logic**: Replace the placeholder in `process_row_with_framework()` with actual RailGuardQL processing
2. **Configure Feedback API**: Update `FEEDBACK_API_URL` with your actual endpoint
3. **Setup Celery**: Configure Celery for production async processing
4. **Add Validation**: Add CSV schema validation based on your framework's input requirements
5. **Error Handling**: Enhance error handling and logging for production use
6. **Frontend Integration**: Build UI components for CSV upload and feedback management

## Security Considerations

- CSV uploads are restricted to authenticated users
- Users can only view their own jobs and feedback (unless admin)
- File size limits should be configured at the web server level
- Consider adding virus scanning for uploaded files in production
- Validate CSV content to prevent injection attacks

## Performance Considerations

- Large CSV files are processed asynchronously to avoid timeouts
- Consider adding rate limiting on upload endpoints
- Monitor batch job queue depth and processing times
- Add database indexes on frequently queried fields (user_id, status, created_at)
