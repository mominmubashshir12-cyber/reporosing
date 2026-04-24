const express = require('express');
const { createProxyMiddleware } = require('http-proxy-middleware');
const { spawn } = require('child_process');
const path = require('path');

const app = express();
const PORT = process.env.PORT || 3000;
// We'll let Streamlit pick a port or just use 8501 
const STREAMLIT_PORT = 8501; 

console.log('Starting Node.js Proxy Server...');

const fs = require('fs');
let pythonCmd = 'python';
if (fs.existsSync(path.join(__dirname, 'venv', 'Scripts', 'python.exe'))) {
    pythonCmd = path.join(__dirname, 'venv', 'Scripts', 'python.exe');
}

const streamlitArgs = [
    '-m', 'streamlit', 
    'run', path.join(__dirname, 'app', 'app.py'),
    '--server.port', STREAMLIT_PORT.toString(),
    '--server.address', '127.0.0.1',
    '--server.headless', 'true'
];

console.log(`Spawning Streamlit with command: ${pythonCmd} ${streamlitArgs.join(' ')}`);

const streamlitProcess = spawn(pythonCmd, streamlitArgs, {
    cwd: __dirname,
    stdio: 'pipe'
});

streamlitProcess.stdout.on('data', (data) => console.log(`[Streamlit]: ${data}`));
streamlitProcess.stderr.on('data', (data) => console.error(`[Streamlit Error]: ${data}`));
streamlitProcess.on('close', (code) => {
    console.log(`Streamlit exited with code ${code}`);
    // If python3 fails, we could try 'python' but typically Hostinger has python3
});

// Delay proxy setup to allow Streamlit to boot
setTimeout(() => {
    console.log(`Setting up proxy to http://127.0.0.1:${STREAMLIT_PORT}`);
    app.use('/', createProxyMiddleware({
        target: `http://127.0.0.1:${STREAMLIT_PORT}`,
        changeOrigin: true,
        ws: true, // Streamlit uses WebSockets
        logLevel: 'debug'
    }));

    app.listen(PORT, () => {
        console.log(`Node.js Proxy listening on port ${PORT}`);
    });
}, 5000);
