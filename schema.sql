-- Riders table
CREATE TABLE riders (
    id SERIAL PRIMARY KEY,
    phone_number VARCHAR(15) UNIQUE NOT NULL,
    name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- Trips table
CREATE TABLE trips (
    id SERIAL PRIMARY KEY,
    rider_id INTEGER NOT NULL REFERENCES riders(id),
    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP,
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, COMPLETED, SOS_TRIGGERED
    emergency_triggered BOOLEAN DEFAULT FALSE
);

-- SOS Alerts table
CREATE TABLE sos_alerts (
    id SERIAL PRIMARY KEY,
    trip_id INTEGER NOT NULL REFERENCES trips(id),
    triggered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    emergency_contacts_notified TEXT[], -- array of phone numbers
    notes TEXT
);

-- Create indexes for fast lookups
CREATE INDEX idx_riders_phone ON riders(phone_number);
CREATE INDEX idx_trips_rider_id ON trips(rider_id);
CREATE INDEX idx_trips_status ON trips(status);
CREATE INDEX idx_sos_trip_id ON sos_alerts(trip_id);
