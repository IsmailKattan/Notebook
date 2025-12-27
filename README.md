# Notebook Application

A Flask-based note-taking application with advanced search capabilities powered by OpenSearch and RAG (Retrieval Augmented Generation) chatbot functionality.

## Features

- 📝 **Note Management**: Create, edit, delete, and organize notes
- 🔍 **Advanced Search**: Hybrid search (semantic + lexical) powered by OpenSearch
- 🤖 **AI Chatbot**: RAG-based chatbot that answers questions using your notes
- 🏷️ **Categories & Tags**: Organize notes with categories and tags
- 🎨 **Color Coding**: Visual organization with color-coded notes
- 👤 **User Authentication**: Secure user registration and login
- 💅 **Modern UI**: Beautiful interface built with Flask, Tailwind CSS, and SCSS

## Tech Stack

- **Backend**: Flask 3.1.2
- **Database**: SQLite with SQLAlchemy
- **Search Engine**: OpenSearch with ML Commons
- **Frontend**: Tailwind CSS, SCSS
- **Authentication**: Flask-Login
- **AI/ML**: OpenSearch ML Commons, Sentence Transformers, Ollama (optional)

## Prerequisites

Before you begin, ensure you have the following installed:

- **Python** 3.8 or higher
- **Node.js** 14.x or higher (for Tailwind CSS)
- **Docker** and **Docker Compose** (for running OpenSearch)
- **npm** or **yarn** (for installing Node.js dependencies)

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd notebook
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv env
env\Scripts\activate

# macOS/Linux
python3 -m venv env
source env/bin/activate
```

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Node.js Dependencies

```bash
npm install
```

### 5. Set Up Environment Variables

Create a `.env` file in the project root:

```env
# Flask Configuration
SECRET_KEY=your-secret-key-here-change-in-production
SQLALCHEMY_DATABASE_URI=sqlite:///notebook.db

# OpenSearch Configuration (default)
OPENSEARCH_HOST=localhost
OPENSEARCH_PORT=9200

# Chatbot Configuration (optional - for RAG chatbot)
OLLAMA_BASE_URL=http://localhost:11434
CHATBOT_MODEL=llama3.1:8b
MAX_CONTEXT_NOTES=5
MAX_CONTEXT_LENGTH=2000
```

### 6. Start OpenSearch with Docker Compose

Before setting up OpenSearch models and indices, you need to start the OpenSearch service using Docker Compose:

```bash
# Start OpenSearch in detached mode
docker-compose up -d

# Check if OpenSearch is running
curl http://localhost:9200
```

You should see a JSON response indicating OpenSearch is running. Wait a minute or two for OpenSearch to fully initialize before proceeding to the next step.

**Note**: The first time you run `docker-compose up`, it will download the OpenSearch image, which may take a few minutes.

To stop OpenSearch when you're done:

```bash
docker-compose down
```

To view OpenSearch logs:

```bash
docker-compose logs -f opensearch
```

## OpenSearch Setup

This application requires OpenSearch with ML Commons plugins. **Make sure OpenSearch is running** (see Step 6 above) before proceeding with these configuration steps:

### Step 1: Configure Cluster Settings

```bash
curl --location --request PUT 'http://localhost:9200/_cluster/settings' \
--header 'Content-Type: application/json' \
--data '{
  "persistent": {
    "plugins.ml_commons.allow_registering_model_via_url": "true",
    "plugins.ml_commons.only_run_on_ml_node": "false",
    "plugins.ml_commons.model_access_control_enabled": "true",
    "plugins.ml_commons.native_memory_threshold": "99"
  }
}'
```

### Step 2: Register Model Group

```bash
curl --location 'localhost:9200/_plugins/_ml/model_groups/_register' \
--header 'Content-Type: application/json' \
--data '{
  "name": "note_search_with_highlighter",
  "description": "Models for note search with highlighter"
}'
```

**Note**: Save the returned `model_group_id` (e.g., `aHkiSpsBv7PT9JWEQJcl`) from the response. You'll need it in the next step.

### Step 3: Register Sentence Transformer Model

```bash
curl --location 'http://localhost:9200/_plugins/_ml/models/_register' \
--header 'Content-Type: application/json' \
--data '{
  "name": "huggingface/sentence-transformers/all-MiniLM-L6-v2",
  "version": "1.0.1",
  "model_format": "TORCH_SCRIPT",
  "model_group" : "aHkiSpsBv7PT9JWEQJcl"
}'
```

Replace `aHkiSpsBv7PT9JWEQJcl` with your actual `model_group_id` from Step 2.

### Step 4: Check Model Registration Status

```bash
curl --location 'http://localhost:9200/_plugins/_ml/tasks/bXkjSpsBv7PT9JWEZZfG'
```

Replace `bXkjSpsBv7PT9JWEZZfG` with the `task_id` returned from Step 3. Wait until the status shows as `COMPLETED`.

### Step 5: Get Model ID

After the model is registered, get the `model_id` from the task response (e.g., `cXkjSpsBv7PT9JWEbZeJ`). You'll need this for the next step.

### Step 6: Create Embedding Pipeline

```bash
curl --location --request PUT 'http://localhost:9200/_ingest/pipeline/note-embedding-pipeline' \
--header 'Content-Type: application/json' \
--data '{
  "description": "Generate embeddings for note content",
  "processors": [
    {
      "text_embedding": {
        "model_id": "cXkjSpsBv7PT9JWEbZeJ",
        "field_map": {
          "content": "content_embedding"
        }
      }
    }
  ]
}'
```

Replace `cXkjSpsBv7PT9JWEbZeJ` with your actual `model_id` from Step 5.

### Step 7: Create Notes Index

```bash
curl --location --request PUT 'http://localhost:9200/notes' \
--header 'Content-Type: application/json' \
--data '{
  "settings": {
    "index": {
      "number_of_shards": 1,
      "number_of_replicas": 0,
      "default_pipeline": "note-embedding-pipeline",
      "knn": true
    },
    "analysis": {
      "analyzer": {
        "default": {
          "type": "standard"
        }
      }
    }
  },
  "mappings": {
    "properties": {
      "note_id": {
            "type": "integer"
        },
        "title": {
            "type": "text",
            "analyzer": "standard"
        },
        "content": {
            "type": "text",
            "analyzer": "standard"
        },
        "text_to_embed": {
            "type": "text"
        },
        "embedding": {
            "type": "knn_vector",
            "dimension": 384, 
            "method": {
                "name": "hnsw",
                "space_type": "cosinesimil",
                "engine": "lucene",
                "parameters": {
                    "ef_construction": 128,
                    "m": 24
                }
            }
        },
        "category": {
            "type": "keyword"
        },
        "tags": {
            "type": "keyword"
        },
        "user_id": {
            "type": "integer"
        },
        "created_at": {
            "type": "date"
        },
        "color": {
            "type": "keyword"
        }
    }
  }
}'
```

### Step 8: Register Semantic Highlighter Model (Optional - for advanced highlighting)

```bash
curl --location 'http://localhost:9200/_plugins/_ml/models/_register?deploy=true' \
--header 'Content-Type: application/json' \
--data '{
  "name": "amazon/sentence-highlighting/opensearch-semantic-highlighter-v1",
  "version": "1.0.0",
  "model_format": "TORCH_SCRIPT",
  "function_name": "QUESTION_ANSWERING"
}'
```

### Step 9: Check Highlighter Model Status

```bash
curl --location 'http://localhost:9200/_plugins/_ml/tasks/DRe_XJsBQ3Oda9xdkRE4'
```

Replace `DRe_XJsBQ3Oda9xdkRE4` with the `task_id` from Step 8.

### Step 10: Create Hybrid RRF Pipeline

```bash
curl --location --request PUT 'http://localhost:9200/_search/pipeline/hybrid-rrf-pipeline' \
--header 'Content-Type: application/json' \
--data '{
  "description": "Post processor for hybrid RRF search",
  "phase_results_processors": [
    {
      "score-ranker-processor": {
        "combination": {
          "technique": "rrf"
        }
      }
    }
  ]
}'
```

### Step 11: Deploy Highlighter Model

```bash
curl --location --request POST 'http://localhost:9200/_plugins/_ml/models/Dhe_XJsBQ3Oda9xdmBFJ/_deploy'
```

Replace `Dhe_XJsBQ3Oda9xdmBFJ` with your actual highlighter model ID from Step 9.

### Step 12: Verify Index Creation

```bash
curl --location 'localhost:9200/_cat/indices'
```

You should see the `notes` index listed.

## Running the Application

### 1. Build Tailwind CSS

Before running the application, build the CSS files:

```bash
# One-time build
npm run build

# Watch mode (automatically rebuilds on file changes)
npm run watch
```

### 2. Start the Flask Application

```bash
python app.py
```

The application will be available at `http://localhost:5000`

### 3. Access the Application

1. Open your browser and navigate to `http://localhost:5000`
2. **Default Login Credentials**:
   - Username: `ismail`
   - Password: `ismail`

**⚠️ Important**: Change the default credentials in production!

## Project Structure

```
notebook/
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── models/              # SQLAlchemy models
│   │   ├── user.py
│   │   ├── note.py
│   │   └── category.py
│   ├── routes/              # Flask blueprints
│   │   ├── auth.py          # Authentication routes
│   │   ├── main.py          # Main/home routes
│   │   ├── note.py          # Note management routes
│   │   └── chatbot.py       # Chatbot API routes
│   ├── services/            # Business logic
│   │   ├── auth_service.py
│   │   ├── note_service.py
│   │   ├── category_service.py
│   │   ├── chatbot_service.py
│   │   └── opensearch_service.py
│   ├── static/              # Static files
│   │   ├── src/             # SCSS source files
│   │   └── dist/            # Compiled CSS (generated)
│   └── templates/           # Jinja2 templates
│       ├── base.html
│       ├── index.html
│       ├── login.html
│       └── register.html
├── instance/                # Instance folder (database, etc.)
├── env/                     # Virtual environment (ignored)
├── app.py                   # Application entry point
├── config.py                # Configuration
├── requirements.txt         # Python dependencies
├── package.json             # Node.js dependencies
├── tailwind.config.js       # Tailwind CSS configuration
└── .env                     # Environment variables (create this)
```

## Default Data

On first run, the application automatically creates:

- **Default Categories**: General, Work, Personal, Study, Health, Finance, Shopping, Travel, Ideas, Projects
- **Default User**: 
  - Username: `ismail`
  - Email: `ismail@blabla.com`
  - Password: `ismail`
- **Sample Notes**: (if configured)

## API Endpoints

### Chatbot API

- `GET /api/chatbot/health` - Health check endpoint
- `POST /api/chatbot/chat` - Chat with the RAG chatbot

For detailed chatbot setup and usage, see [CHATBOT_SETUP.md](./CHATBOT_SETUP.md)

## Development

### Running in Development Mode

The application runs in development mode by default with:
- Debug mode enabled
- Auto-reload on code changes
- Detailed error messages

### Building CSS for Production

```bash
npm run build
```

This compiles SCSS and Tailwind CSS into `app/static/dist/output.css`.

## Troubleshooting

### OpenSearch Connection Issues

- Ensure OpenSearch is running on `localhost:9200`
- Check firewall settings
- Verify OpenSearch cluster is healthy: `curl http://localhost:9200/_cluster/health`

### Model Registration Issues

- Ensure ML Commons plugin is installed in OpenSearch
- Check model registration task status using the task_id
- Verify sufficient memory is available for model loading

### Database Issues

- Delete `instance/notebook.db` to reset the database
- The application will recreate tables on next startup

### CSS Not Loading

- Run `npm run build` to compile Tailwind CSS
- Check browser console for 404 errors
- Verify `app/static/dist/output.css` exists


