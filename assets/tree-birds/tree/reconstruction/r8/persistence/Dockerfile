FROM docker.io/library/debian@sha256:110eb7328fd5fe79e6ffe98b9049db1d444f645f6978f5b3575aefdf998d4dea
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    blender=4.3.2+dfsg-2 blender-data=4.3.2+dfsg-2 python3-numpy=1:2.2.4+ds-1 python3-zstandard=0.23.0-4 \
    libzstd1=1.5.7+dfsg-1+deb13u1 zstd=1.5.7+dfsg-1+deb13u1 \
 && dpkg-query -W blender blender-data python3-numpy python3-zstandard libzstd1 zstd
ENV PYTHONDONTWRITEBYTECODE=1
