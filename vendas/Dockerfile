# Etapa 1: compila usando a imagem com o SDK do .NET
FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
WORKDIR /src
COPY *.csproj ./
RUN dotnet restore
COPY . .
RUN dotnet publish -c Release -o /app/publish --no-restore

# Etapa 2: imagem final, só com o runtime (menor)
FROM mcr.microsoft.com/dotnet/aspnet:10.0
WORKDIR /app
COPY --from=build /app/publish .
ENV ASPNETCORE_ENVIRONMENT=Production
EXPOSE 8080
# O Render informa a porta pela variável PORT
CMD ASPNETCORE_URLS=http://0.0.0.0:${PORT:-8080} dotnet Vendas.Api.dll