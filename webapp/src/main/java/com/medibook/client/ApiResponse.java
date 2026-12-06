package com.medibook.client;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;

public class ApiResponse {

    public static final String SERVICE_UNAVAILABLE_MESSAGE = "This service is temporarily unavailable, please try again";

    private final int statusCode;
    private final JsonElement json;
    private final String errorCode;
    private final String errorMessage;
    private final boolean serviceDown;

    public ApiResponse(int statusCode, JsonElement json, String errorCode, String errorMessage, boolean serviceDown) {
        this.statusCode = statusCode;
        this.json = json;
        this.errorCode = errorCode;
        this.errorMessage = errorMessage;
        this.serviceDown = serviceDown;
    }

    public static ApiResponse serviceUnavailable() {
        return new ApiResponse(503, null, "SERVICE_UNAVAILABLE", SERVICE_UNAVAILABLE_MESSAGE, true);
    }

    public boolean isSuccess() {
        return !serviceDown && statusCode >= 200 && statusCode < 300;
    }

    public int getStatusCode() {
        return statusCode;
    }

    public JsonElement getJson() {
        return json;
    }

    public JsonObject getJsonObject() {
        return (json != null && json.isJsonObject()) ? json.getAsJsonObject() : null;
    }

    public String getErrorCode() {
        return errorCode;
    }

    public String getErrorMessage() {
        if (errorMessage != null && !errorMessage.isBlank()) {
            return errorMessage;
        }
        return serviceDown || statusCode == 503
                ? SERVICE_UNAVAILABLE_MESSAGE
                : "Request failed (HTTP " + statusCode + ").";
    }

    public boolean isServiceDown() {
        return serviceDown;
    }
}
