# Step 1: Build the Vite app
FROM node:20-alpine AS build

WORKDIR /app

# Vite inlines VITE_* variables at build time, so the API URL is a build argument.
ARG VITE_API_URL
ENV VITE_API_URL=${VITE_API_URL}

COPY ./frontend/package*.json ./
RUN npm ci

COPY ./frontend .
RUN npm run build

# Step 2: Serve the built app with a full Node image (not Alpine)
FROM node:20

WORKDIR /app

RUN npm install -g serve

COPY --from=build /app/dist ./dist

EXPOSE 8080

CMD ["serve", "-s", "dist", "-l", "8080"]
