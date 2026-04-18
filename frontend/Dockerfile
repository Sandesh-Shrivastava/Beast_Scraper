FROM node:20-slim

WORKDIR /app

# For demo, we assume the user might not have run npm install yet
# So we use a simple command to keep it running
CMD ["sh", "-c", "npm install && npm run dev -- --host"]
