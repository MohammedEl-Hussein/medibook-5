package com.medibook.servlet;

import com.google.gson.JsonObject;
import com.medibook.client.ApiClient;
import com.medibook.client.ApiResponse;
import com.medibook.config.AppConfig;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;
import java.util.LinkedHashMap;
import java.util.Map;

@WebServlet("/login")
public class LoginServlet extends HttpServlet {

    private final ApiClient apiClient = new ApiClient();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        HttpSession session = req.getSession(false);
        if (session != null && session.getAttribute("patient_id") != null) {
            resp.sendRedirect(req.getContextPath() + "/doctors");
            return;
        }
        req.getRequestDispatcher("/login.jsp").forward(req, resp);
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        String email = req.getParameter("email") == null ? "" : req.getParameter("email").trim();
        String password = req.getParameter("password") == null ? "" : req.getParameter("password");

        Map<String, Object> body = new LinkedHashMap<>();
        body.put("email", email);
        body.put("password", password);

        ApiResponse apiResponse = apiClient.post(
                AppConfig.getPatientServiceUrl() + "/api/patients/login", body);

        if (!apiResponse.isSuccess()) {
            req.setAttribute("errorMessage", apiResponse.getErrorMessage());
            req.setAttribute("formEmail", email);
            req.getRequestDispatcher("/login.jsp").forward(req, resp);
            return;
        }

        JsonObject json = apiResponse.getJsonObject();
        if (json == null || !json.has("patient_id")) {
            req.setAttribute("errorMessage", "Unexpected response from Patient Service.");
            req.setAttribute("formEmail", email);
            req.getRequestDispatcher("/login.jsp").forward(req, resp);
            return;
        }

        int patientId = json.get("patient_id").getAsInt();
        String patientName = (json.has("name") && !json.get("name").isJsonNull())
                ? json.get("name").getAsString()
                : "Patient #" + patientId;

        HttpSession session = req.getSession(true);
        session.setAttribute("patient_id", patientId);
        session.setAttribute("patient_name", patientName);

        resp.sendRedirect(req.getContextPath() + "/doctors");
    }
}
