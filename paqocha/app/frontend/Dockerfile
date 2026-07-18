#Docker Multistage
# First stage
# Use node 22.20 and the alpine 3.21 base image (Mini OS)
FROM node:22.20-alpine3.21 AS builder

# Create app directory and 
WORKDIR /app/

# Activate pnpm
RUN corepack enable 

# Copy package.json and package-lock.json files and install
COPY package*.json pnpm-lock.yaml pnpm-workspace.yaml ./

# install static versions
RUN pnpm install --frozen-lockfile

COPY . .

ARG NEXT_PUBLIC_API_URL=http://localhost:8000
ENV NEXT_PUBLIC_API_URL=$NEXT_PUBLIC_API_URL

# Build the project
RUN pnpm run build
# Delete dev dependences
RUN pnpm prune --prod

# Second stage
# * run is used on build time -> Create a new layer
# * CMD is used container ejecution time

FROM node:22.20-alpine3.21 AS runner
WORKDIR /app

RUN corepack enable

# COPIAR LO NECESARIO:
# 1. package.json (para saber que scripts correr)
COPY --from=builder /app/package.json ./
# 2. node_modules (las librerías descargadas)
COPY --from=builder /app/node_modules ./node_modules
# 3. .next (aplicación compilada)
COPY --from=builder /app/.next ./.next
# 4. public (imágenes, favicons, etc.)
COPY --from=builder /app/public ./public

ENV NEXT_TELEMETRY_DISABLED=1
ENV PORT=3000
ENV NEXT_PUBLIC_API_URL=$NEXT_PUBLIC_API_URL
###  Exponemos el puerto (es solo formalismo, en realidad no hace nada) -> Documentacion
EXPOSE 3000

CMD [ "node_modules/.bin/next", "start" ]
