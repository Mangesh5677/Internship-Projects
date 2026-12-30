
package com.mangesh.chatbotbackend.controller;

import com.mangesh.chatbotbackend.entity.ChatMessage;
import com.mangesh.chatbotbackend.service.ChatService;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.bind.annotation.CrossOrigin;

import java.util.List;

@CrossOrigin(origins = "http://localhost:5173")
@RestController
@RequestMapping("/api/chat")
public class ChatController {

    private final ChatService chatService;


    public ChatController(ChatService chatService) {
        this.chatService = chatService;
    }

    @PostMapping("/send")
    public ChatMessage sendMessage(@Valid @RequestBody ChatMessage message) {
        return chatService.sendMessage(message);
    }

    @GetMapping("/history/{customerId}")
    public List<ChatMessage> getChatHistory(
            @PathVariable Long customerId) {

        return chatService.getChatHistory(customerId);
    }
}
