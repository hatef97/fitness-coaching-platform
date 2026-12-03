FROM node:24.22.3-bookworm-slim AS dependencies
WORKDIR /app
ENV NEXT_TELEMETRY_DISABLED=1
COPY package.json package-lock.json ./
RUN --mount=type=cache,id=fcp-p1001-npm,target=/root/.npm npm ci --fetch-retries=3 --fetch-timeout=600000 --loglevel=info

FROM dependencies AS development
COPY . .
EXPOSE 3000
CMD ["npm", "run", "dev"]

FROM dependencies AS build
ARG FCP_BUILD_NODE_OPTIONS=--max-old-space-size=768
COPY . .
RUN NODE_OPTIONS="$FCP_BUILD_NODE_OPTIONS" npm run typecheck && NODE_OPTIONS="$FCP_BUILD_NODE_OPTIONS" npm run build

FROM node:24.22.3-bookworm-slim AS runtime
WORKDIR /app
ENV NODE_ENV=production NEXT_TELEMETRY_DISABLED=1 HOSTNAME=0.0.0.0
COPY --from=build --chown=node:node /app/public ./public
COPY --from=build --chown=node:node /app/.next/standalone ./
COPY --from=build --chown=node:node /app/.next/static ./.next/static
USER node
EXPOSE 3000
CMD ["node", "server.js"]
