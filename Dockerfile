# The release workflow overrides this default with the discovered version.
ARG CADDY_VERSION=2.11.9

# Compile Caddy and the selected Cloudflare module using the official builder
FROM caddy:${CADDY_VERSION}-builder AS builder

ARG CADDY_VERSION
ARG CADDY_CF_VERSION=latest

# Build this custom module, and add it to our version of Caddy
RUN xcaddy build "v${CADDY_VERSION}" \
    --with "github.com/caddy-dns/cloudflare@${CADDY_CF_VERSION}"

# Keep the official runtime image and replace its binary with the custom build
FROM caddy:${CADDY_VERSION}
COPY --from=builder /usr/bin/caddy /usr/bin/caddy
