package com.medibook.servlet;

import com.medibook.client.ApiClient;
import com.medibook.client.ApiResponse;
import com.medibook.config.AppConfig;
import com.medibook.model.BookingConfirmation;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;
import java.util.LinkedHashMap;
import java.util.Map;

@WebServlet("/book")
public class BookServlet extends HttpServlet {

    private final ApiClient apiClient = new ApiClient();

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        Integer patientId = ServletHelper.getSessionPatientId(req);
        Integer doctorId = ServletHelper.parsePositiveInt(req.getParameter("doctor_id"));
        Integer slotId = ServletHelper.parsePositiveInt(req.getParameter("slot_id"));
        String reason = req.getParameter("reason") == null ? "" : req.getParameter("reason").trim();

        if (patientId == null) {
            resp.sendRedirect(req.getContextPath() + "/login.jsp");
            return;
        }
        if (doctorId == null || slotId == null) {
            ServletHelper.forwardError(req, resp, 400, "VALIDATION_ERROR",
                    "Missing doctor or slot selection. Please pick a time slot again.",
                    req.getContextPath() + "/doctors");
            return;
        }
        if (reason.isEmpty()) {
            ServletHelper.forwardError(req, resp, 400, "VALIDATION_ERROR",
                    "Please enter a reason for your visit.",
                    req.getContextPath() + "/quote?doctor_id=" + doctorId + "&slot_id=" + slotId);
            return;
        }

        Map<String, Object> body = new LinkedHashMap<>();
        body.put("patient_id", patientId);
        body.put("doctor_id", doctorId);
        body.put("slot_id", slotId);
        body.put("reason", reason);

        ApiResponse bookResp = apiClient.post(
                AppConfig.getAppointmentServiceUrl() + "/api/appointments/book", body);

        if (!bookResp.isSuccess()) {
            ServletHelper.forwardError(req, resp, bookResp,
                    req.getContextPath() + "/slots?doctor_id=" + doctorId);
            return;
        }

        BookingConfirmation confirmation = ApiClient.gson().fromJson(
                bookResp.getJson(), BookingConfirmation.class);

        req.setAttribute("confirmation", confirmation);
        req.setAttribute("reason", reason);
        req.getRequestDispatcher("/confirmation.jsp").forward(req, resp);
    }
}
