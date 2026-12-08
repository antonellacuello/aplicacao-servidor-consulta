
FROM debian:bookworm-slim AS build

# Instala ferramentas essenciais
RUN apt-get update && apt-get install -y \
    curl \
    git \
    unzip \
    xz-utils \
    zip \
    && rm -rf /var/lib/apt/lists/*

# Baixa o Flutter estável
RUN git clone --depth 1 -b stable https://github.com/flutter/flutter.git /flutter

ENV PATH="/flutter/bin:${PATH}"

# Cria usuário sem privilégios e transfere o Flutter
RUN useradd -m -u 1000 flutter \
    && chown -R flutter:flutter /flutter

# A partir daqui, executa os comandos como usuário flutter
USER flutter

RUN git config --global --add safe.directory /flutter

WORKDIR /app

# Copia os arquivos com as permissões corretas
COPY --chown=flutter:flutter pubspec.yaml ./

# Instala as dependências
RUN flutter pub get

# Copia o restante do projeto
COPY --chown=flutter:flutter . .

# Compila o Flutter Web
ARG API_BASE_URL=https://aplicacao-servidor-consulta.onrender.com
RUN flutter build web --release --dart-define=API_BASE_URL=${API_BASE_URL}

# Servidor Nginx
FROM nginx:alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/build/web /usr/share/nginx/html

EXPOSE 10000

CMD ["nginx", "-g", "daemon off;"]
