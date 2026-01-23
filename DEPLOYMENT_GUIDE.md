# 🚀 Deployment Guide - STEM Star Platform

## Deploy to Render.com (FREE & EASY)

### Prerequisites
- GitHub account
- Render.com account (free - sign up at https://render.com)
- Your code pushed to GitHub

---

## Step 1: Push Your Code to GitHub

If you haven't already:

```bash
git init
git add .
git commit -m "Initial commit - STEM Star Platform"
git remote add origin https://github.com/YOUR-USERNAME/stem-star.git
git push -u origin main
```

---

## Step 2: Deploy on Render

1. **Go to Render Dashboard**
   - Visit https://dashboard.render.com
   - Click "New +" → "Web Service"

2. **Connect Your Repository**
   - Connect your GitHub account
   - Select your `stem-star` repository

3. **Configure the Service**
   - **Name**: `stem-star` (or your preferred name)
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Instance Type**: `Free`

4. **Add Environment Variables**
   Click "Advanced" and add:
   - `SECRET_KEY`: Generate a random string (e.g., use https://randomkeygen.com/)
   - `FLASK_ENV`: `production`

5. **Click "Create Web Service"**
   - Render will automatically build and deploy your app
   - You'll get a free URL like: `https://stem-star.onrender.com`

---

## Step 3: Connect Your Own Domain (Optional)

### If you have a domain (e.g., from Namecheap, GoDaddy):

1. **In Render Dashboard:**
   - Go to your service → "Settings" → "Custom Domains"
   - Click "Add Custom Domain"
   - Enter your domain: `www.yourdomain.com`

2. **In Your Domain Registrar (Namecheap/GoDaddy):**
   - Go to DNS settings
   - Add a CNAME record:
     - **Host**: `www`
     - **Value**: `stem-star.onrender.com` (your Render URL)
     - **TTL**: Automatic
   
3. **Wait for DNS Propagation**
   - Usually takes 5-30 minutes
   - Your site will be live at `https://www.yourdomain.com`

---

## Alternative: Quick Domain Options

### Free Subdomains:
- Your app automatically gets: `https://stem-star.onrender.com`
- No cost, works immediately

### Buy a Domain:
- **Namecheap**: ~$10-15/year (https://namecheap.com)
- **Google Domains**: ~$12/year
- **Porkbun**: ~$9/year

---

## Important Notes

⚠️ **Free Tier Limitations:**
- Render free tier sleeps after 15 min of inactivity
- First request after sleep takes ~30 seconds to wake up
- Perfect for demos and testing
- Upgrade to paid ($7/month) for always-on service

🔒 **Security:**
- Never commit your `.env` file to GitHub
- Always use environment variables for secrets
- The `SECRET_KEY` should be unique and random

📊 **Database:**
- Free tier uses SQLite (perfect for demos)
- For production with many users, upgrade to PostgreSQL
- Render provides free PostgreSQL databases

---

## Troubleshooting

### App won't start?
- Check logs in Render dashboard
- Verify `requirements.txt` has all dependencies
- Ensure `gunicorn` is installed

### Domain not connecting?
- Wait 30 minutes for DNS propagation
- Verify CNAME record is correct
- Check Render custom domain status

### Database issues?
- Free tier SQLite is cleared on each deploy
- For persistent data, use Render PostgreSQL
- Check database connection string in logs

---

## Next Steps After Deployment

1. ✅ Test registration and login
2. ✅ Create some demo content
3. ✅ Share your URL with others
4. ✅ Monitor in Render dashboard
5. ✅ Consider upgrading if you get popular!

---

**Your app will be live at:** `https://stem-star.onrender.com` (or your custom domain)

Happy deploying! 🎉
