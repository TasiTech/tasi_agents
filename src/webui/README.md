# TASI Agents WebUI (React + TypeScript)

## Development

From the repository root, start the API with an initial administrator account and install dependencies using the [development guide](../../README_EN.md#development). Then run the WebUI.

```bash
bash scripts/dev/run_webui.sh --port 5173 --strictPort
```

Open `http://127.0.0.1:5173`. Vite forwards `/api` requests and WebSocket connections to `http://127.0.0.1:10706` by default. Set `TASI_DEV_API_URL` to use another API endpoint.

## Build and test

```bash
npm --prefix src/webui run build
npm --prefix src/webui run test:security
```
