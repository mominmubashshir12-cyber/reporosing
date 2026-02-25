# Deploying DrugRepur AI to Hostinger Node.js Web App
 
This project has been updated so that you can easily deploy it on Hostinger's **Node.js Web App** platform through GitHub.

## How it works
Hostinger's Node.js environment is designed for JavaScript apps, but your app is written in Python (Streamlit). To solve this:
1. `server.js` serves as the entry point (the Node.js application).
2. When Hostinger starts `server.js`, it automatically spawns the Streamlit application in the background.
3. The Node.js server proxies (forwards) all web traffic to your Python app.
4. During deployment, the `postinstall` script in `package.json` will automatically install the necessary Python dependencies (`requirements.txt`).

## Step-by-Step Deployment Guide

1. **Push your code to GitHub**
   Commit all the changes (including the new `server.js` and updated `package.json`) to your GitHub repository.
   ```bash
   git add .
   git commit -m "Add Node.js wrapper for Hostinger deployment"
   git push origin main
   ```

2. **Connect to Hostinger**
   - Go to your Hostinger hPanel.
   - Select **Websites** -> **Manage** -> **Advanced** -> **Node.js**.

3. **Configure the Node.js App**
   - **Application path:** Select the folder linked to your GitHub repository.
   - **Application Environment:** `Production` (or `Development`).
   - **Application startup file:** `server.js`
   - **Document Root:** (leave as default or point to the same folder)

4. **Install Dependencies**
   - In the Node.js app dashboard, click **Run NPM Install** (or run `npm install` via the shell/SSH).
   - This will install the Node.js modules (`express`, `http-proxy-middleware`) AND automatically execute `pip install -r requirements.txt` to install your Python packages thanks to the `postinstall` script in `package.json`.

5. **Start / Restart App**
   - Click **Restart** or **Start** in the Hostinger Node.js app panel.
   - Hostinger will run `node server.js` which will launch your web application.

> [!NOTE]
> If you encounter issues where `pip install` fails due to Hostinger's environment restrictions on shared hosting, you can SSH into your Hostinger shell, navigate to the web directory, and run `pip3 install --user -r requirements.txt` manually before starting the app.
