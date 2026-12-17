package com.medibook.servlet;

import com.medibook.client.ApiResponse;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;

final class ServletHelper {

    private ServletHelper() {
    }

    static void forwardError(
            HttpServletRequest req,
            HttpServletResponse resp,
            ApiResponse apiResponse,
            String backUrl) throws ServletException, IOException {
        forwardError(
                req,
                resp,
                apiResponse.getStatusCode(),
                apiResponse.getErrorCode(),
                apiResponse.getErrorMessage(),
                backUrl);
    }

    static void forwardError(
            HttpServletRequest req,
            HttpServletResponse resp,
            int statusCode,
            String errorCode,
            String errorMessage,
            String backUrl) throws ServletException, IOException {
        req.setAttribute("statusCode", statusCode);
        req.setAttribute("errorCode", errorCode);
        req.setAttribute("errorMessage", errorMessage);
        req.setAttribute("backUrl", backUrl);
        req.getRequestDispatcher("/error.jsp").forward(req, resp);
    }

    static Integer getSessionPatientId(HttpServletRequest req) {
        HttpSession session = req.getSession(false);
        if (session == null) {
            return null;
        }
        Object id = session.getAttribute("patient_id");
        if (id instanceof Number) {
            return ((Number) id).intValue();
        }
        return null;
    }

    static Integer parsePositiveInt(String raw) {
        if (raw == null || raw.isBlank()) {
            return null;
        }
        try {
            int val = Integer.parseInt(raw.trim());
            return val > 0 ? val : null;
        } catch (NumberFormatException e) {
            return null;
        }
    }
}
