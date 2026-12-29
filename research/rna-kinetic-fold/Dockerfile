# rnakf container (UNTESTED: Docker is not available on the development machine; see docs/reproducibility/).
FROM python:3.11-slim
WORKDIR /opt/rnakf
RUN pip install --no-cache-dir "ViennaRNA==2.7.2" numpy scipy pandas matplotlib scikit-learn fastapi uvicorn \
    python-multipart pyyaml drtransformer==1.0
COPY pyproject.toml README.md ./
COPY src ./src
COPY app ./app
COPY models/release ./models/release
RUN pip install --no-cache-dir -e .
RUN useradd --create-home rnakf && chown -R rnakf /opt/rnakf
USER rnakf
EXPOSE 8765
CMD ["python", "-m", "uvicorn", "rnakf.api.server:app", "--host", "0.0.0.0", "--port", "8765"]
