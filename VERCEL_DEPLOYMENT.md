# Deploying SnipLink to Vercel

## Prerequisites
1. Install Vercel CLI: `npm i -g vercel`
2. Have a GitHub/GitLab account
3. Your code should be in a Git repository

## Deployment Steps

### 1. Install Vercel CLI
```bash
npm i -g vercel
```

### 2. Login to Vercel
```bash
vercel login
```

### 3. Deploy from your project directory
```bash
cd /path/to/sniplink
vercel
```

### 4. Follow the prompts:
- Set up and deploy: `Y`
- Which scope: Select your account
- Link to existing project: `N`
- Project name: `sniplink` (or your preferred name)
- In which directory: `./` (current directory)
- Override settings: `N`

### 5. Deploy to production
```bash
vercel --prod
```

## Important Notes

### Database Limitations
- **Vercel is serverless**: Each function call is stateless
- **In-memory SQLite**: Data will be lost between function calls
- **Not suitable for production**: This is a demo deployment

### For Production Use
Consider these alternatives:
- **Railway.app**: Supports persistent databases
- **Render.com**: Good for Flask apps with databases
- **Fly.io**: Excellent for stateful applications
- **DigitalOcean App Platform**: Great for production apps

### Environment Variables (Optional)
You can set these in Vercel dashboard:
- `SECRET_KEY`: Your secret key
- `PREFERRED_URL_SCHEME`: `https`

## Testing Your Deployment
After deployment, Vercel will provide you with:
- Production URL: `https://your-app.vercel.app`
- Preview URLs for future deployments

## Limitations
- ✅ URL shortening works
- ✅ QR code generation works
- ❌ Data persistence (resets on each function call)
- ❌ Click tracking (resets on each function call)
- ❌ Custom aliases (resets on each function call)

## Alternative: Railway.app (Recommended for Production)
```bash
# Install Railway CLI
npm i -g @railway/cli

# Login and deploy
railway login
railway init
railway up
```

Railway provides persistent PostgreSQL databases and is much better suited for this type of application. 