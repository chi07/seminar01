FROM postgres:16-alpine
COPY *.sql /sql/
COPY --chmod=0755 migrate.sh /sql/migrate.sh
COPY --chmod=0755 00_init.sh /docker-entrypoint-initdb.d/00_init.sh
COPY 09_checkout_hardening.sql /docker-entrypoint-initdb.d/09_checkout_hardening.sql
