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

@WebServlet("/cancel")
public class CancelServlet extends HttpServlet {

    private final ApiClient apiClient = new ApiClient();

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        Integer appointmentId = ServletHelper.parsePositiveInt(req.getParameter("appointment_id"));
        if (appointmentId == null) {
            ServletHelper.forwardError(req, resp, 400, "VALIDATION_ERROR",
                    "Invalid appointment ID provided for cancellation.",
                    req.getContextPath() + "/my-appointments");
            return;
        }

        String url = AppConfig.getAppointmentServiceUrl() + "/api/appointments/" + appointmentId + "/cancel";
        ApiResponse apiResponse = apiClient.put(url, null);

        if (!apiResponse.isSuccess()) {
            ServletHelper.forwardError(req, resp, apiResponse, req.getContextPath() + "/my-appointments");
            return;
        }

        resp.sendRedirect(req.getContextPath() + "/my-appointments?cancelled=1");
    }
}
