# frontend/Dockerfile

# Stage 1: Build the Vue app
FROM node:18-alpine AS build
WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .
RUN npm run build

# Stage 2: Serve the built app with Nginx
FROM nginx:1.27-alpine

# Copy built static files into Nginx html root
COPY --from=build /app/dist /usr/share/nginx/html

# Use our SPA nginx config (with try_files /index.html)
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
