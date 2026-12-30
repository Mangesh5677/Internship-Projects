
package com.mangesh.chatbotbackend.service;

import com.mangesh.chatbotbackend.entity.ChatMessage;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

@Service
public class GroqService {

    private final RestClient restClient;

    public GroqService(@Value("${groq.api.key}") String apiKey) {

        this.restClient = RestClient.builder()
                .baseUrl("https://api.groq.com/openai/v1")
                .defaultHeader("Authorization", "Bearer " + apiKey)
                .defaultHeader("Content-Type", "application/json")
                .build();
    }

    public String generateResponse(List<ChatMessage> chatHistory) {

        List<Map<String, String>> messages = new ArrayList<>();

        // System instruction
        messages.add(Map.of(
                "role", "system",
                "content", "You are a helpful customer support assistant. Give clear and polite answers."
        ));

        // Add previous conversation
        for (ChatMessage chat : chatHistory) {

            String role = "BOT".equalsIgnoreCase(chat.getSender())
                    ? "assistant"
                    : "user";

            messages.add(Map.of(
                    "role", role,
                    "content", chat.getMessage()
            ));
        }

        Map<String, Object> requestBody = Map.of(
                "model", "qwen/qwen3.8-27b",
                "messages", messages
        );

        Map response = restClient.post()
                .uri("/chat/completions")
                .body(requestBody)
                .retrieve()
                .body(Map.class);

        if (response == null) {
            throw new RuntimeException("Empty response from Groq");
        }

        List choices = (List) response.get("choices");
        Map firstChoice = (Map) choices.get(0);
        Map message = (Map) firstChoice.get("message");

        return message.get("content").toString();
    }
}
