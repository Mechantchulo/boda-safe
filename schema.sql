
-- BodaSafe MVP PostgreSQL schema

-- Table: riders
-- Stores registered boda riders
-- id: Unique identifier for each rider
-- phone_number: Used as the rider's login and lookup; must be unique
-- national_id: Kenyan national ID for KYC
-- rider_code: 4-digit code passengers use to identify the rider; must be unique
-- created_at: When the rider registered


-- rider_code: Always the last 4 hex digits of the UUID (deterministic, unique)
CREATE TABLE riders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    phone_number TEXT NOT NULL UNIQUE,
    national_id TEXT NOT NULL,
    rider_code CHAR(4) GENERATED ALWAYS AS (RIGHT(REPLACE(id::text, '-', ''), 4)) STORED UNIQUE,
    created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now()
);

CREATE INDEX idx_riders_phone_number ON riders(phone_number);

-- Table: trips
-- Stores all trips (active, completed, or SOS)
-- id: Unique trip identifier
-- rider_id: Foreign key to riders
-- passenger_phone: Phone number of the passenger for this trip
-- ride_code: 4-digit code for SOS and trip lookup; must be unique
-- status: Current state of the trip
-- started_at: When the trip started
-- ended_at: When the trip ended (nullable for active trips)

CREATE TYPE trip_status AS ENUM ('active', 'completed', 'sos');

CREATE TABLE trips (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    rider_id UUID NOT NULL REFERENCES riders(id) ON DELETE CASCADE,
    passenger_phone TEXT NOT NULL,
    ride_code CHAR(4) NOT NULL UNIQUE,
    status trip_status NOT NULL DEFAULT 'active',
    started_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    ended_at TIMESTAMP WITHOUT TIME ZONE
);

-- Table: emergency_contacts
-- Stores trusted contacts for each passenger
-- id: Unique identifier for the contact
-- passenger_phone: The passenger's phone number (indexed for lookup)
-- contact_phone: The trusted contact's phone number
-- contact_name: Name of the trusted contact

CREATE TABLE emergency_contacts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    passenger_phone TEXT NOT NULL,
    contact_phone TEXT NOT NULL,
    contact_name TEXT,
    -- Index for fast lookup of a passenger's contacts
    CONSTRAINT unique_passenger_contact UNIQUE (passenger_phone, contact_phone)
);

CREATE INDEX idx_emergency_contacts_passenger_phone ON emergency_contacts(passenger_phone);

-- MVP DEFERRED (post-MVP suggestions):
-- - Add audit fields (updated_at, updated_by) for better traceability
-- - Add soft-delete flags for GDPR compliance
-- - Add more granular status fields (e.g., trip cancellation reasons)
-- - Add multi-language support for names
-- - Add phone number normalization/validation constraints
-- - Add notification logs for SMS/SOS delivery tracking
