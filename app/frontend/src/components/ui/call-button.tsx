import { useState } from "react";
import { Button } from "./button";

interface CallButtonProps {
    className?: string;
}

export function CallButton({ className = "" }: CallButtonProps) {
    const [phoneNumber, setPhoneNumber] = useState("");
    const [isCallInProgress, setIsCallInProgress] = useState(false);

    const handleMakeCall = async () => {
        if (!phoneNumber) {
            alert("Please enter a phone number");
            return;
        }

        try {
            setIsCallInProgress(true);
            // Use the appropriate backend URL
            const response = await fetch("/make-call", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    Accept: "application/json"
                },
                body: JSON.stringify({ to_phone_number: phoneNumber }),
                mode: "cors"
            });

            if (!response.ok) {
                const errorText = await response.text();
                try {
                    const errorData = JSON.parse(errorText);
                    throw new Error(errorData.error || "Failed to initiate call");
                } catch (e) {
                    throw new Error(`Failed to initiate call: ${errorText || response.statusText}`);
                }
            }

            const data = await response.json();
            if (data.status === "success") {
                alert("Call initiated successfully!");
            } else {
                alert("Failed to initiate call: " + (data.error || "Unknown error"));
            }
        } catch (error) {
            console.error("Call error:", error);
            alert(error instanceof Error ? error.message : "Error making call");
        } finally {
            setIsCallInProgress(false);
        }
    };

    return (
        <div className={`flex flex-col items-center gap-2 ${className}`}>
            <input
                type="tel"
                placeholder="Enter phone number (+1234567890)"
                value={phoneNumber}
                onChange={e => setPhoneNumber(e.target.value)}
                className="w-60 rounded-lg border border-gray-300 px-4 py-2 focus:border-purple-500 focus:outline-none"
            />
            <Button onClick={handleMakeCall} disabled={isCallInProgress} className="h-12 w-60 bg-blue-500 hover:bg-blue-600 disabled:bg-gray-400">
                {isCallInProgress ? "Initiating call..." : "Make Call"}
            </Button>
        </div>
    );
}
