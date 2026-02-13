# 🚀 Deploy DrugRepur AI to Streamlit Cloud

## Quick 5-Minute Deployment

Streamlit Cloud is the easiest way to deploy your app - it's **free**, **fast**, and requires **no server management**.

### Prerequisites
- GitHub account
- Your code in a GitHub repository

---

## Step 1: Push to GitHub

If not already done:

```bash
cd c:\Users\USER\drug_repurposing_ai

# Initialize git (if needed)
git init

# Create .gitignore
echo "*.pyc
__pycache__/
*.pkl
dist/
build/
node_modules/
src-tauri/target/
.env" > .gitignore

# Add files
git add .
git commit -m "Initial commit - DrugRepur AI"

# Push to GitHub (create repo first on github.com)
git remote add origin https://github.com/YOUR_USERNAME/drug_repurposing_ai.git
git push -u origin main
```

---

## Step 2: Deploy to Streamlit Cloud

1. **Go to**: https://share.streamlit.io/
2. **Sign in** with GitHub
3. **Click "New app"**
4. **Fill in**:
   - Repository: `YOUR_USERNAME/drug_repurposing_ai`
   - Branch: `main`
   - Main file path: `app/app.py`
5. **Click "Deploy"**

That's it! Your app will be live in ~5 minutes at:
```
https://YOUR_USERNAME-drug-repurposing-ai.streamlit.app
```

---

## Step 3: Configure Advanced Settings (Optional)

In the Streamlit Cloud dashboard:

### Secrets (if needed)
```toml
# .streamlit/secrets.toml
[general]
api_key = "your-api-key"
```

### Python Version
Create `runtime.txt`:
```
python-3.10
```

### Resource Limits
- Free tier: 1 CPU, 800MB RAM
- Enough for this app!

---

## Troubleshooting

### Issue: Large model files fail to upload

**Solution 1**: Use Git LFS for large files
```bash
git lfs install
git lfs track "*.pkl"
git lfs track "*.json"
git add .gitattributes
git commit -m "Add Git LFS"
git push
```

**Solution 2**: Download models on first run
```python
# In app.py
if not os.path.exists('model/trained_model.pkl'):
    download_model_from_cloud()
```

### Issue: Out of memory

**Solution**: Upgrade to Streamlit Cloud Pro ($20/month) for more resources

### Issue: App crashes on startup

**Solution**: Check logs in Streamlit Cloud dashboard and verify requirements.txt

---

## Alternative: Docker Deployment

If you prefer Docker for AWS/Azure:

### Dockerfile
```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app/app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### Build and Run
```bash
docker build -t drugrepur-ai .
docker run -p 8501:8501 drugrepur-ai
```

---

## Cost Comparison

| Platform | Cost | Setup Time | Maintenance |
|----------|------|------------|-------------|
| **Streamlit Cloud** | Free | 5 min | None |
| AWS EC2 | $10-50/mo | 30 min | Medium |
| Azure App Service | $15-100/mo | 45 min | Medium |
| Heroku | $7-25/mo | 20 min | Low |
| Docker (self-host) | $5-20/mo | 1 hour | High |

**Recommendation**: Start with Streamlit Cloud (free), upgrade if needed.

---

## Sharing Your App

Once deployed, share the URL:
```
https://drugrepur-ai.streamlit.app
```

**Features**:
- ✅ HTTPS enabled
- ✅ Auto-updates on git push
- ✅ Free SSL certificate
- ✅ No server management
- ✅ Automatic restarts

---

## Next Steps After Deployment

1. **Add custom domain** (optional, paid feature)
2. **Enable authentication** (Streamlit Cloud Pro)
3. **Monitor usage** in dashboard
4. **Update app**: Just `git push`!

---

## Local Testing Before Deploy

Always test locally:
```bash
streamlit run app/app.py
```

Your app is already tested and working! ✅

---

## Deployment Checklist

- [ ] Code on GitHub
- [ ] requirements.txt up to date
- [ ] Large files handled (Git LFS or download)
- [ ] Secrets configured (if any)
- [ ] Test locally one more time
- [ ] Deploy via Streamlit Cloud
- [ ] Test deployed URL
- [ ] Share with team!

---

**Total Time**: 5-10 minutes
**Total Cost**: $0 (free tier)
**Difficulty**: Very Easy ⭐

You're ready to share DrugRepur AI with the world! 🚀
