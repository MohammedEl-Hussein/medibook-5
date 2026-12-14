package com.medibook.model;

import com.google.gson.annotations.SerializedName;

public class BookingConfirmation {

    @SerializedName("appointment_id")
    private int appointmentId;

    private String status;
    private DoctorSummary doctor;
    private SlotSummary slot;
    private InvoiceSummary invoice;
    private String notification;

    public int getAppointmentId() {
        return appointmentId;
    }

    public String getStatus() {
        return status;
    }

    public DoctorSummary getDoctor() {
        return doctor;
    }

    public SlotSummary getSlot() {
        return slot;
    }

    public InvoiceSummary getInvoice() {
        return invoice;
    }

    public String getNotification() {
        return notification;
    }

    public static class DoctorSummary {

        @SerializedName("doctor_id")
        private int doctorId;

        private String name;
        private String room;

        public int getDoctorId() {
            return doctorId;
        }

        public String getName() {
            return name;
        }

        public String getRoom() {
            return room;
        }
    }

    public static class SlotSummary {

        @SerializedName("slot_id")
        private int slotId;

        @SerializedName("slot_date")
        private String slotDate;

        @SerializedName("start_time")
        private String startTime;

        public int getSlotId() {
            return slotId;
        }

        public String getSlotDate() {
            return slotDate;
        }

        public String getStartTime() {
            return startTime;
        }
    }

    public static class InvoiceSummary {

        private double total;

        @SerializedName("insurance_covered")
        private double insuranceCovered;

        @SerializedName("booking_fee")
        private double bookingFee;

        public double getTotal() {
            return total;
        }

        public double getInsuranceCovered() {
            return insuranceCovered;
        }

        public double getBookingFee() {
            return bookingFee;
        }
    }
}
