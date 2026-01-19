FROM postgres:16-alpine

# Set timezone
ENV TZ=Asia/Jakarta

# Copy initialization scripts
COPY init/*.sql /docker-entrypoint-initdb.d/

EXPOSE 5432
