# DOCX Processing System Environment Variables
# Append this section to your .env.example file

# ===== DOCX PROCESSING SYSTEM CONFIGURATION =====

# LibreOffice Conversion Service
LIBREOFFICE_SERVICE_URL=http://localhost:8080
LIBREOFFICE_HEALTH_CHECK_TIMEOUT=10000          # Health check timeout in ms
LIBREOFFICE_CONVERSION_TIMEOUT=60000            # Conversion timeout in ms (60 seconds)
LIBREOFFICE_MAX_RETRIES=3                       # Max retry attempts for failed conversions

# File Processing Limits
MAX_DOCX_FILE_SIZE=52428800                     # 50MB max DOCX file size (in bytes)
MAX_BATCH_FILES=10                              # Max files per batch upload
MAX_EXPORT_FILES=20                             # Max files per ZIP export
TEMP_FILE_TTL=3600000                           # Temp file cleanup time (1 hour in ms)
STREAM_CHUNK_SIZE=65536                         # 64KB chunk size for stream processing

# Worker Thread Configuration
CONVERSION_WORKER_THREADS=4                     # Number of worker threads for conversions
WORKER_TIMEOUT=60000                            # Worker timeout in ms
WORKER_MAX_MEMORY=512                           # Max memory per worker in MB
WORKER_RESTART_ON_FAILURE=true                  # Auto-restart failed workers

# Redis Caching for DOCX Processing
DOCX_CACHE_TTL=3600                            # DOCX conversion cache TTL (1 hour)
CONVERSION_CACHE_TTL=3600                       # Conversion result cache TTL (1 hour)
DOCUMENT_CACHE_TTL=86400                        # Document cache TTL (24 hours)
CACHE_COMPRESSION_ENABLED=true                  # Enable cache compression
CACHE_COMPRESSION_THRESHOLD=1024                # Compress cached items larger than 1KB

# WebSocket Configuration
WS_HEARTBEAT_INTERVAL=30000                     # WebSocket heartbeat interval (30 seconds)
WS_RECONNECT_ATTEMPTS=5                         # Max WebSocket reconnection attempts
WS_RECONNECT_INTERVAL=3000                      # WebSocket reconnection interval (3 seconds)
WS_MAX_CONNECTIONS_PER_USER=5                   # Max WebSocket connections per user
WS_MESSAGE_SIZE_LIMIT=1048576                   # Max WebSocket message size (1MB)

# Document Collaboration
COLLABORATION_ENABLED=true                      # Enable real-time collaboration
AUTOSAVE_INTERVAL=2000                         # Auto-save interval in ms (2 seconds)
DOCUMENT_LOCK_TIMEOUT=300000                    # Document lock timeout (5 minutes)
MAX_COLLABORATORS_PER_DOCUMENT=10               # Max collaborators per document

# Export System
EXPORT_QUEUE_ENABLED=true                       # Enable export job queue
EXPORT_PROGRESS_TRACKING=true                   # Enable export progress tracking
EXPORT_CLEANUP_INTERVAL=3600000                 # Export file cleanup interval (1 hour)
ZIP_COMPRESSION_LEVEL=6                         # ZIP compression level (0-9)
EXPORT_MAX_CONCURRENT_JOBS=3                    # Max concurrent export jobs

# Template System
TEMPLATE_DIRECTORY=./docker/libreoffice/templates  # Template directory path
DEFAULT_TEMPLATE=professional                   # Default template name
TEMPLATE_CACHE_ENABLED=true                     # Enable template caching
CUSTOM_TEMPLATES_ENABLED=true                   # Allow custom templates

# Performance & Monitoring
CONVERSION_METRICS_ENABLED=true                 # Enable conversion metrics
PERFORMANCE_LOGGING=true                        # Enable performance logging
MEMORY_USAGE_MONITORING=true                    # Monitor memory usage
CONVERSION_ANALYTICS=true                       # Track conversion analytics
ERROR_REPORTING_ENABLED=true                    # Enable error reporting

# Security Settings
FILE_VALIDATION_ENABLED=true                    # Enable file validation
CONTENT_SANITIZATION=true                       # Enable HTML content sanitization
MALWARE_SCANNING=false                          # Enable malware scanning (requires ClamAV)
UPLOAD_RATE_LIMITING=true                       # Enable upload rate limiting
CONVERSION_RATE_LIMITING=true                   # Enable conversion rate limiting

# Rate Limits (requests per time window)
DOCX_UPLOAD_RATE_LIMIT=10                      # Max DOCX uploads per minute per user
CONVERSION_RATE_LIMIT=5                         # Max conversions per minute per user
EXPORT_RATE_LIMIT=3                            # Max exports per minute per user
BATCH_RATE_LIMIT=2                             # Max batch operations per minute per user

# Development & Debug Settings
DOCX_DEBUG_MODE=false                          # Enable debug mode for DOCX processing
CONVERSION_LOGGING_VERBOSE=false                # Enable verbose conversion logging
SAVE_TEMP_FILES_ON_ERROR=false                 # Keep temp files when errors occur (debug)
MOCK_LIBREOFFICE_SERVICE=false                 # Mock LibreOffice service for testing

# Docker Configuration (when using Docker Compose)
DOCKER_LIBREOFFICE_MEMORY_LIMIT=1g             # LibreOffice container memory limit
DOCKER_LIBREOFFICE_CPU_LIMIT=1.0               # LibreOffice container CPU limit
DOCKER_REDIS_MEMORY_LIMIT=512m                 # Redis container memory limit
DOCKER_POSTGRES_MEMORY_LIMIT=1g                # PostgreSQL container memory limit

# Health Check Configuration
HEALTH_CHECK_ENABLED=true                       # Enable health checks
HEALTH_CHECK_INTERVAL=30000                     # Health check interval (30 seconds)
LIBREOFFICE_HEALTH_ENDPOINT=/health             # LibreOffice health check endpoint
REDIS_HEALTH_CHECK_TIMEOUT=5000                 # Redis health check timeout
DATABASE_HEALTH_CHECK_TIMEOUT=5000              # Database health check timeout

# Backup & Recovery
AUTO_BACKUP_ENABLED=false                       # Enable automatic backups
BACKUP_INTERVAL=86400000                        # Backup interval (24 hours)
BACKUP_RETENTION_DAYS=7                         # Keep backups for 7 days
DISASTER_RECOVERY_ENABLED=false                 # Enable disaster recovery

# Feature Flags
DOCX_PROCESSING_ENABLED=true                    # Master switch for DOCX processing
BATCH_PROCESSING_ENABLED=true                   # Enable batch processing
REAL_TIME_COLLABORATION_ENABLED=true            # Enable real-time collaboration
ADVANCED_TEMPLATES_ENABLED=true                 # Enable advanced template features
CONVERSION_ANALYTICS_ENABLED=true               # Enable conversion analytics
EXPORT_SYSTEM_ENABLED=true                      # Enable export system

# ===== END DOCX PROCESSING SYSTEM CONFIGURATION =====
