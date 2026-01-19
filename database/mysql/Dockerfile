FROM mysql:8.0

# Set timezone
ENV TZ=Asia/Jakarta

# Copy initialization scripts
COPY init/*.sql /docker-entrypoint-initdb.d/

EXPOSE 3306
