import { useState } from "react";
import { Mic, MicOff } from "lucide-react";
import { useTranslation } from "react-i18next";

import { Button } from "@/components/ui/button";
import { CallButton } from "@/components/ui/call-button";
import { GroundingFiles } from "@/components/ui/grounding-files";
import StatusMessageText from "@/components/ui/status-message-text";
import GroundingFileView from "@/components/ui/grounding-file-view";
import StatusMessage from "@/components/ui/status-message";

import useRealTime from "@/hooks/useRealtime";
import useAudioRecorder from "@/hooks/useAudioRecorder";
import useAudioPlayer from "@/hooks/useAudioPlayer";

import { GroundingFile, ToolResult } from "./types";

import logo from "./assets/logo.svg";

function App() {
    const [isRecording, setIsRecording] = useState(false);
    const [groundingFiles, setGroundingFiles] = useState<GroundingFile[]>([]);
    const [selectedFile, setSelectedFile] = useState<GroundingFile | null>(null);
    const [messages, setMessages] = useState<Array<{ isUser: boolean; text: string }>>([]);
    const [currentAssistantMessage, setCurrentAssistantMessage] = useState("");
    const [isGroundingFilesPanelOpen, setIsGroundingFilesPanelOpen] = useState(true);

    const { startSession, addUserAudio, inputAudioBufferClear } = useRealTime({
        enableInputAudioTranscription: true,
        onWebSocketOpen: () => console.log("WebSocket connection opened"),
        onWebSocketClose: () => console.log("WebSocket connection closed"),
        onWebSocketError: event => console.error("WebSocket error:", event),
        onWebSocketMessage: event => console.log("WebSocket message:", JSON.parse(event.data)),
        onReceivedError: message => console.error("error", message),
        onReceivedResponseAudioDelta: message => {
            isRecording && playAudio(message.delta);
        },
        onReceivedResponseAudioTranscriptDelta: message => {
            setCurrentAssistantMessage(prev => prev + message.delta);
        },
        onReceivedResponseDone: () => {
            if (currentAssistantMessage) {
                setMessages(prev => [...prev, { isUser: false, text: currentAssistantMessage }]);
                setCurrentAssistantMessage("");
            }
        },
        onReceivedInputAudioTranscriptionCompleted: message => {
            if (message.transcript) {
                setMessages(prev => [...prev, { isUser: true, text: message.transcript }]);
            }
        },
        onReceivedInputAudioBufferSpeechStarted: () => {
            stopAudioPlayer();
        },
        onReceivedExtensionMiddleTierToolResponse: message => {
            const result: ToolResult = JSON.parse(message.tool_result);

            const files: GroundingFile[] = result.sources.map(x => {
                return { id: x.chunk_id, name: x.title, content: x.chunk };
            });

            setGroundingFiles(prev => [...prev, ...files]);
        }
    });

    const { reset: resetAudioPlayer, play: playAudio, stop: stopAudioPlayer } = useAudioPlayer();
    const { start: startAudioRecording, stop: stopAudioRecording } = useAudioRecorder({ onAudioRecorded: addUserAudio });

    const onToggleListening = async () => {
        if (!isRecording) {
            startSession();
            await startAudioRecording();
            resetAudioPlayer();
            setCurrentAssistantMessage("");
            setMessages([]);

            setIsRecording(true);
        } else {
            await stopAudioRecording();
            stopAudioPlayer();
            inputAudioBufferClear();

            setIsRecording(false);
        }
    };

    const { t } = useTranslation();

    return (
        <div className="fixed inset-0 flex flex-col bg-gray-100 text-gray-900">
            {/* Logo */}
            <div className="absolute left-4 top-4 z-10">
                <img src={logo} alt="Azure logo" className="h-16 w-16" />
            </div>

            {/* Main content wrapper */}
            <div className="flex flex-1 overflow-hidden">
                {/* Main chat area */}
                <div className="flex flex-1 flex-col">
                    {/* Fixed header */}
                    <div className="flex-none py-8 text-center">
                        <h1 className="bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-4xl font-bold text-transparent md:text-7xl">
                            {t("app.title")}
                        </h1>
                    </div>

                    {/* Chat container */}
                    <div className="flex flex-1 flex-col overflow-hidden px-4">
                        {/* Scrollable conversation area */}
                        <div className="flex-1 overflow-y-auto">
                            <div className="mx-auto max-w-2xl">
                                <StatusMessageText
                                    messages={[...messages, ...(currentAssistantMessage ? [{ isUser: false, text: currentAssistantMessage }] : [])]}
                                />
                            </div>
                        </div>

                        {/* Fixed bottom controls */}
                        <div className="flex-none py-4">
                            <div className="mx-auto max-w-2xl">
                                <StatusMessage isRecording={isRecording} />
                                <div className="mt-2 flex flex-col items-center gap-4">
                                    <Button
                                        onClick={onToggleListening}
                                        className={`h-12 w-60 ${isRecording ? "bg-red-600 hover:bg-red-700" : "bg-purple-500 hover:bg-purple-600"}`}
                                        aria-label={isRecording ? t("app.stopRecording") : t("app.startRecording")}
                                    >
                                        {isRecording ? (
                                            <>
                                                <MicOff className="mr-2 h-4 w-4" />
                                                {t("app.stopConversation")}
                                            </>
                                        ) : (
                                            <>
                                                <Mic className="mr-2 h-6 w-6" />
                                            </>
                                        )}
                                    </Button>
                                    <CallButton />
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                {/* Toggle button for grounding files panel - only shown when files exist */}
                {groundingFiles.length > 0 && !isGroundingFilesPanelOpen && (
                    <button
                        onClick={() => setIsGroundingFilesPanelOpen(true)}
                        className="absolute right-4 top-4 rounded-lg bg-purple-500 px-4 py-2 text-white hover:bg-purple-600"
                        aria-label="Show grounding files"
                    >
                        Show Files
                    </button>
                )}

                {/* Right panel for grounding files - only shown when files exist and panel is open */}
                {groundingFiles.length > 0 && isGroundingFilesPanelOpen && (
                    <div className="relative w-96 overflow-y-auto border-l border-gray-200 bg-white">
                        <div className="p-6">
                            <div className="mb-4 flex items-center justify-between">
                                <h2 className="text-lg font-semibold">{t("groundingFiles.title")}</h2>
                                <button
                                    onClick={() => setIsGroundingFilesPanelOpen(false)}
                                    className="rounded-lg bg-gray-100 p-2 text-gray-600 hover:bg-gray-200"
                                    aria-label="Close grounding files panel"
                                >
                                    <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                                        <path
                                            fillRule="evenodd"
                                            d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z"
                                            clipRule="evenodd"
                                        />
                                    </svg>
                                </button>
                            </div>
                            <GroundingFiles files={groundingFiles} onSelected={setSelectedFile} />
                        </div>
                    </div>
                )}
            </div>

            {/* Fixed footer */}
            <div className="flex-none py-4 text-center">
                <p>{t("app.footer")}</p>
            </div>

            <GroundingFileView groundingFile={selectedFile} onClosed={() => setSelectedFile(null)} />
        </div>
    );
}

export default App;
