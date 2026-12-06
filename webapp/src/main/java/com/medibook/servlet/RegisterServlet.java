package com.medibook.servlet;

import com.medibook.client.ApiClient;
import com.medibook.client.ApiResponse;
import com.medibook.config.AppConfig;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;
import java.util.LinkedHashMap;
import java.util.Map;

@WebServlet("/register")
public class RegisterServlet extends HttpServlet {

    private final ApiClient apiClient = new ApiClient();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        req.getRequestDispatcher("/register.jsp").forward(req, resp);
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        String name = trim(req.getParameter("name"));
        String email = trim(req.getParameter("email"));
        String phone = trim(req.getParameter("phone"));
        String password = req.getParameter("password") == null ? "" : req.getParameter("password");
        String planCode = trim(req.getParameter("insurance_plan_code"));

        Map<String, Object> body = new LinkedHashMap<>();
        body.put("name", name);
        body.put("email", email);
        body.put("phone", phone);
        body.put("password", password);
        if (!planCode.isEmpty()) {
            body.put("insurance_plan_code", planCode);
        }

        ApiResponse apiResponse = apiClient.post(
                AppConfig.getPatientServiceUrl() + "/api/patients/register", body);

        if (!apiResponse.isSuccess()) {
            req.setAttribute("errorMessage", apiResponse.getErrorMessage());
            req.setAttribute("formName", name);
            req.setAttribute("formEmail", email);
            req.setAttribute("formPhone", phone);
            req.setAttribute("formInsurance", planCode);
            req.getRequestDispatcher("/register.jsp").forward(req, resp);
            return;
        }

        resp.sendRedirect(req.getContextPath() + "/login.jsp?registered=1");
    }

    private String trim(String value) {
        return value == null ? "" : value.trim();
    }
}
