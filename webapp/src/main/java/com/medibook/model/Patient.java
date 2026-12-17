package com.medibook.model;

import com.google.gson.annotations.SerializedName;

public class Patient {

    @SerializedName("patient_id")
    private int patientId;

    private String name;
    private String email;
    private String phone;

    @SerializedName("insurance_plan_code")
    private String insurancePlanCode;

    @SerializedName("completed_visits")
    private int completedVisits;

    public int getPatientId() {
        return patientId;
    }

    public void setPatientId(int patientId) {
        this.patientId = patientId;
    }

    public String getName() {
        return name;
    }

    public String getEmail() {
        return email;
    }

    public String getPhone() {
        return phone;
    }

    public String getInsurancePlanCode() {
        return insurancePlanCode;
    }

    public int getCompletedVisits() {
        return completedVisits;
    }
}
