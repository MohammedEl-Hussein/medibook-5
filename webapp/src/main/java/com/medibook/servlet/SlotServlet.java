package com.medibook.servlet;

import com.google.gson.JsonElement;
import com.medibook.client.ApiClient;
import com.medibook.client.ApiResponse;
import com.medibook.config.AppConfig;
import com.medibook.model.Doctor;
import com.medibook.model.Slot;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@WebServlet("/slots")
public class SlotServlet extends HttpServlet {

    private final ApiClient apiClient = new ApiClient();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        Integer doctorId = parsePositiveInt(req.getParameter("doctor_id"));
        if (doctorId == null) {
            req.setAttribute("errorMessage", "Please choose a valid doctor.");
            req.setAttribute("slotsByDate", Map.of());
            req.getRequestDispatcher("/slots.jsp").forward(req, resp);
            return;
        }

        String date = req.getParameter("date");
        date = date == null ? "" : date.trim();

        String doctorUrl = AppConfig.getDoctorServiceUrl() + "/api/doctors/" + doctorId;
        ApiResponse doctorResp = apiClient.get(doctorUrl);
        if (!doctorResp.isSuccess()) {
            req.setAttribute("errorMessage", doctorResp.getErrorMessage());
            req.setAttribute("slotsByDate", Map.of());
            req.getRequestDispatcher("/slots.jsp").forward(req, resp);
            return;
        }

        Doctor doctor = ApiClient.gson().fromJson(doctorResp.getJson(), Doctor.class);

        String slotsUrl = doctorUrl + "/slots";
        if (!date.isEmpty()) {
            slotsUrl += "?date=" + ApiClient.encode(date);
        }

        ApiResponse slotsResp = apiClient.get(slotsUrl);
        if (!slotsResp.isSuccess()) {
            req.setAttribute("errorMessage", slotsResp.getErrorMessage());
            req.setAttribute("doctor", doctor);
            req.setAttribute("slotsByDate", Map.of());
            req.setAttribute("selectedDate", date);
            req.getRequestDispatcher("/slots.jsp").forward(req, resp);
            return;
        }

        Map<String, List<Slot>> slotsByDate = groupByDate(parseSlots(slotsResp.getJson()));

        req.setAttribute("doctor", doctor);
        req.setAttribute("slotsByDate", slotsByDate);
        req.setAttribute("selectedDate", date);
        req.getRequestDispatcher("/slots.jsp").forward(req, resp);
    }

    private Integer parsePositiveInt(String raw) {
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

    private List<Slot> parseSlots(JsonElement json) {
        List<Slot> list = new ArrayList<>();
        if (json != null && json.isJsonArray()) {
            for (JsonElement item : json.getAsJsonArray()) {
                list.add(ApiClient.gson().fromJson(item, Slot.class));
            }
        }
        return list;
    }

    private Map<String, List<Slot>> groupByDate(List<Slot> slots) {
        Map<String, List<Slot>> grouped = new LinkedHashMap<>();
        for (Slot slot : slots) {
            String key = slot.getSlotDate() != null ? slot.getSlotDate() : "Unknown Date";
            grouped.computeIfAbsent(key, k -> new ArrayList<>()).add(slot);
        }
        return grouped;
    }
}
