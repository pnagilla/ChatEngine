# Troubleshooting Guide

Common issues and solutions for Chat Engine.

## Installation Issues

### Docker Compose Fails to Start

**Problem**: Services fail to start or crash immediately

**Solutions:**
1. Check Docker is running: `docker ps`
2. Check logs: `docker-compose logs service-name`
3. Ensure ports are not in use:
   ```bash
   lsof -i :8000  # API Gateway
   lsof -i :5173  # Frontend
   lsof -i :5432  # PostgreSQL
   lsof -i :6379  # Redis
   ```
4. Rebuild containers: `docker-compose up -d --build`
5. Clean volumes: `docker-compose down -v` (⚠️ deletes data)

### Database Connection Errors

**Problem**: `Connection refused` or `Database does not exist`

**Solutions:**
1. Wait for PostgreSQL to be ready:
   ```bash
   docker-compose exec postgres pg_isready
   ```
2. Create database manually:
   ```bash
   docker-compose exec postgres createdb -U chatengine chatengine
   ```
3. Run migrations:
   ```bash
   docker-compose exec api-gateway alembic upgrade head
   ```

### Ollama Model Loading Issues

**Problem**: Model not found or loading fails

**Solutions:**
1. Check Ollama is running:
   ```bash
   docker-compose exec ollama ollama list
   ```
2. Pull required model:
   ```bash
   docker-compose exec ollama ollama pull llama3.3:70b
   ```
3. Check disk space (models are large!)
4. Increase Docker memory allocation (8GB+ recommended)

## Runtime Issues

### WebSocket Connection Fails

**Problem**: Messages don't stream, connection drops

**Solutions:**
1. Check WebSocket service is running:
   ```bash
   docker-compose ps websocket-service
   ```
2. Check browser console for errors
3. Verify WebSocket URL in frontend `.env`
4. Check firewall/proxy settings
5. Try disabling browser extensions
6. Clear browser cache and cookies

### Slow Response Times

**Problem**: AI responses take too long

**Solutions:**
1. **First Time**: Model loading can take 1-2 minutes
2. **Check CPU/GPU usage**: Models need resources
3. **Try faster model**: Switch to Mistral 7B or Phi-3
4. **Reduce context**: Start new conversation
5. **Check Ollama logs**:
   ```bash
   docker-compose logs ollama
   ```

### File Upload Fails

**Problem**: Cannot upload files or upload errors

**Solutions:**
1. Check file size (max 50MB by default)
2. Verify file type is supported
3. Check file service logs:
   ```bash
   docker-compose logs file-service
   ```
4. Ensure upload directory has permissions
5. Check disk space

### Authentication Issues

**Problem**: Cannot log in or session expires

**Solutions:**
1. Clear browser local storage
2. Check Redis is running:
   ```bash
   docker-compose exec redis redis-cli ping
   ```
3. Verify JWT secret key in `.env`
4. Check user service logs:
   ```bash
   docker-compose logs user-service
   ```

## Development Issues

### Frontend Build Errors

**Problem**: `npm run build` fails

**Solutions:**
1. Delete `node_modules` and reinstall:
   ```bash
   rm -rf node_modules package-lock.json
   npm install
   ```
2. Clear Vite cache:
   ```bash
   rm -rf node_modules/.vite
   ```
3. Check TypeScript errors: `npm run type-check`
4. Update dependencies: `npm update`

### Backend Import Errors

**Problem**: `ModuleNotFoundError` or import issues

**Solutions:**
1. Verify Python path:
   ```bash
   export PYTHONPATH=/path/to/ChatEngine/backend
   ```
2. Reinstall dependencies:
   ```bash
   pip install -r requirements.txt --force-reinstall
   ```
3. Check virtual environment is activated
4. Use absolute imports from `backend.`

### Database Migration Issues

**Problem**: Migration fails or database out of sync

**Solutions:**
1. Check current revision:
   ```bash
   alembic current
   ```
2. View migration history:
   ```bash
   alembic history
   ```
3. Downgrade and re-upgrade:
   ```bash
   alembic downgrade -1
   alembic upgrade head
   ```
4. If corrupted, reset (⚠️ deletes data):
   ```bash
   alembic downgrade base
   alembic upgrade head
   ```

### CORS Errors

**Problem**: Browser blocks API requests

**Solutions:**
1. Add frontend URL to `BACKEND_CORS_ORIGINS` in backend `.env`
2. Restart API Gateway
3. Check browser network tab for error details
4. Ensure API Gateway is running
5. Try different browser (debugging)

## Performance Issues

### High Memory Usage

**Problem**: Services consuming too much memory

**Solutions:**
1. Limit Docker memory: Edit `docker-compose.yml`
   ```yaml
   deploy:
     resources:
       limits:
         memory: 2G
   ```
2. Use smaller models
3. Reduce connection pool sizes
4. Enable Redis memory eviction
5. Monitor with: `docker stats`

### Database Performance

**Problem**: Slow queries

**Solutions:**
1. Add indexes to frequently queried columns
2. Use `EXPLAIN ANALYZE` for slow queries
3. Increase PostgreSQL shared_buffers
4. Enable query logging
5. Consider read replicas for scaling

### Redis Issues

**Problem**: Cache misses or connection errors

**Solutions:**
1. Check Redis memory usage:
   ```bash
   docker-compose exec redis redis-cli INFO memory
   ```
2. Set eviction policy in redis.conf:
   ```
   maxmemory-policy allkeys-lru
   ```
3. Increase maxmemory
4. Monitor with: `redis-cli MONITOR`

## Debugging

### Enable Debug Logging

**Backend:**
```bash
# In .env
DEBUG=True
LOG_LEVEL=DEBUG
```

**Frontend:**
```javascript
// In browser console
localStorage.setItem('debug', '*')
```

### View All Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api-gateway

# Last 100 lines
docker-compose logs --tail=100

# Follow logs
docker-compose logs -f --tail=100
```

### Database Debugging

```bash
# Connect to database
docker-compose exec postgres psql -U chatengine

# List tables
\dt

# View table schema
\d table_name

# Run query
SELECT * FROM users LIMIT 10;
```

### Redis Debugging

```bash
# Connect to Redis
docker-compose exec redis redis-cli

# View all keys
KEYS *

# Get value
GET key_name

# Monitor commands
MONITOR
```

## Getting Help

### Information to Provide

When reporting issues, include:
1. Operating system and version
2. Docker version: `docker --version`
3. Error messages (full stack trace)
4. Service logs: `docker-compose logs service-name`
5. Steps to reproduce
6. Expected vs actual behavior

### Resources

- **Documentation**: Check other docs in `/docs` folder
- **GitHub Issues**: Search existing issues
- **Logs**: Always check logs first
- **Community**: Join discussions

### Still Stuck?

1. Search GitHub issues
2. Create new issue with template
3. Include all requested information
4. Be patient and respectful

---

## Quick Reference

### Common Commands

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Restart service
docker-compose restart service-name

# Stop all services
docker-compose down

# Remove everything (including data!)
docker-compose down -v

# Rebuild specific service
docker-compose up -d --build service-name

# Run migrations
docker-compose exec api-gateway alembic upgrade head

# Access database
docker-compose exec postgres psql -U chatengine

# Access Redis
docker-compose exec redis redis-cli

# Pull AI model
docker-compose exec ollama ollama pull model-name
```

### Health Check URLs

- Frontend: http://localhost:5173
- API Gateway: http://localhost:8000/health
- User Service: http://localhost:8001/health
- Conversation Service: http://localhost:8002/health
- Model Router: http://localhost:8003/health
- Inference Service: http://localhost:8004/health
- WebSocket Service: http://localhost:8005/health
- File Service: http://localhost:8006/health
- Search Service: http://localhost:8007/health

---

**Still having issues? Don't hesitate to ask for help!** 🚑
