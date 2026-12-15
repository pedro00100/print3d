# 3D lab: Sculta + CalculiX + Gmsh + Python (numpy/scipy/trimesh/opencv).
# Sculta is built from source at a PINNED commit (the audited one) with --locked.
FROM docker.io/library/rust:1.83-slim AS build
ARG SCULTA_REF=bdf85539a2b458ba50e2acd92ec8a15d3bbc048b
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates && rm -rf /var/lib/apt/lists/*
WORKDIR /src
RUN git init -q . && git remote add origin https://github.com/wrong-nebula/sculta \
 && git fetch -q --depth 1 origin "$SCULTA_REF" && git checkout -q FETCH_HEAD \
 && cargo build --release --locked -p sculta-cli -p sculta-mcp

FROM docker.io/library/ubuntu:24.04
RUN apt-get update && apt-get install -y --no-install-recommends \
      calculix-ccx gmsh python3 python3-venv python3-pip python3-numpy python3-scipy python3-opencv \
 && rm -rf /var/lib/apt/lists/* \
 && python3 -m venv --system-site-packages /opt/venv && /opt/venv/bin/pip install --no-cache-dir trimesh
ENV PATH=/opt/venv/bin:$PATH
COPY --from=build /src/target/release/sculta /src/target/release/sculta-mcp /usr/local/bin/
RUN useradd -m lab
USER lab
WORKDIR /work
