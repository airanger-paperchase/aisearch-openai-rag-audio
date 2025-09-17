import React from "react";

interface Message {
    isUser: boolean;
    text: string;
}

interface StatusMessageTextProps {
    messages: Message[];
}

const StatusMessageText: React.FC<StatusMessageTextProps> = ({ messages }) => {
    if (!messages.length) return null;

    return (
        <div className="min-h-full w-full space-y-4 p-4">
            {messages.map((message, index) => (
                <div key={index} className={`flex ${message.isUser ? "justify-end" : "justify-start"}`}>
                    <div className={`max-w-[80%] rounded-lg p-4 ${message.isUser ? "ml-4 bg-purple-500 text-white" : "mr-4 bg-white shadow"}`}>
                        <p className={message.isUser ? "text-white" : "text-gray-700"}>{message.text}</p>
                    </div>
                </div>
            ))}
        </div>
    );
};

export default StatusMessageText;
