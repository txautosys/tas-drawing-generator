# The generator and its tests on Linux. The title block's font (Tahoma) is not in the image:
# mount a licensed copy and name it in TAS_TITLE_FONT.
#
#   docker build -t tas-drawing-generator .
#   docker run --rm -v "C:/Windows/Fonts/tahoma.ttf:/fonts/tahoma.ttf:ro" tas-drawing-generator
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 TAS_TITLE_FONT=/fonts/tahoma.ttf
WORKDIR /app
COPY requirements.txt requirements-server.txt requirements-dev.txt ./
RUN pip install --no-cache-dir -r requirements.txt -r requirements-server.txt -r requirements-dev.txt
COPY generator generator
COPY server server
COPY standards standards
COPY Library Library
COPY examples examples
COPY tests tests

CMD ["python", "-m", "pytest", "tests", "-q"]
