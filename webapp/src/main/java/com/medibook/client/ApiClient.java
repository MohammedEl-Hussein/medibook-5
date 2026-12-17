package com.medibook.client;

import com.google.gson.Gson;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.google.gson.JsonSyntaxException;
import com.medibook.config.AppConfig;

import java.io.IOException;
import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;

public class ApiClient {

    private static final Gson GSON = new Gson();
    private final HttpClient httpClient;
    private final Duration requestTimeout;

    public ApiClient() {
        this(AppConfig.getTimeoutSeconds(), AppConfig.getReadTimeoutSeconds());
    }

    public ApiClient(int connectTimeoutSeconds, int requestTimeoutSeconds) {
        this.httpClient = HttpClient.newBuilder()
                .connectTimeout(Duration.ofSeconds(connectTimeoutSeconds))
                .build();
        this.requestTimeout = Duration.ofSeconds(requestTimeoutSeconds);
    }

    public static Gson gson() {
        return GSON;
    }

    public static String encode(String value) {
        return URLEncoder.encode(value == null ? "" : value, StandardCharsets.UTF_8);
    }

    public ApiResponse get(String url) {
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(url))
                .timeout(requestTimeout)
                .header("Accept", "application/json")
                .GET()
                .build();
        return send(request);
    }

    public ApiResponse post(String url, Object payload) {
        String jsonBody = payload == null ? "{}" : GSON.toJson(payload);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(url))
                .timeout(requestTimeout)
                .header("Accept", "application/json")
                .header("Content-Type", "application/json; charset=UTF-8")
                .POST(HttpRequest.BodyPublishers.ofString(jsonBody, StandardCharsets.UTF_8))
                .build();
        return send(request);
    }

    public ApiResponse put(String url, Object payload) {
        String jsonBody = payload == null ? "{}" : GSON.toJson(payload);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(url))
                .timeout(requestTimeout)
                .header("Accept", "application/json")
                .header("Content-Type", "application/json; charset=UTF-8")
                .PUT(HttpRequest.BodyPublishers.ofString(jsonBody, StandardCharsets.UTF_8))
                .build();
        return send(request);
    }

    private ApiResponse send(HttpRequest request) {
        try {
            HttpResponse<String> response = httpClient.send(request,
                    HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
            int status = response.statusCode();
            String body = response.body() == null ? "" : response.body();

            JsonElement parsed = null;
            if (!body.isBlank()) {
                try {
                    parsed = JsonParser.parseString(body);
                } catch (JsonSyntaxException ignored) {
                    parsed = null;
                }
            }

            if (status >= 200 && status < 300) {
                return new ApiResponse(status, parsed, null, null, false);
            }

            String errorCode = null;
            String errorMessage = null;
            if (parsed != null && parsed.isJsonObject()) {
                JsonObject obj = parsed.getAsJsonObject();
                if (obj.has("error") && obj.get("error").isJsonObject()) {
                    JsonObject err = obj.getAsJsonObject("error");
                    if (err.has("code") && !err.get("code").isJsonNull()) {
                        errorCode = err.get("code").getAsString();
                    }
                    if (err.has("message") && !err.get("message").isJsonNull()) {
                        errorMessage = err.get("message").getAsString();
                    }
                }
            }

            if (status == 503 && (errorMessage == null || errorMessage.isBlank())) {
                errorCode = errorCode != null ? errorCode : "SERVICE_UNAVAILABLE";
                errorMessage = ApiResponse.SERVICE_UNAVAILABLE_MESSAGE;
            }
            return new ApiResponse(status, parsed, errorCode, errorMessage, status == 503);
        } catch (IOException e) {
            return ApiResponse.serviceUnavailable();
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            return ApiResponse.serviceUnavailable();
        }
    }
}
