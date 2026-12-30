package com.mangesh.chatbotbackend.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/chatbot")
public class ChatbotController {

    @GetMapping("/welcome")
    public String welcome() {
        return "Welcome to AI Customer Support Chatbot!";
    }
}
