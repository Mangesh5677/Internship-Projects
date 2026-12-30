package com.mangesh.chatbotbackend.service;

import com.mangesh.chatbotbackend.entity.Customer;
import com.mangesh.chatbotbackend.exception.ResourceNotFoundException;
import com.mangesh.chatbotbackend.repository.CustomerRepository;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
public class CustomerService {

    private final CustomerRepository customerRepository;

    public CustomerService(CustomerRepository customerRepository) {
        this.customerRepository = customerRepository;
    }

    public Customer saveCustomer(Customer customer) {
        return customerRepository.save(customer);
    }

    public List<Customer> getAllCustomers() {
        return customerRepository.findAll();
    }


    public Customer getCustomerById(Long id) {
        return customerRepository.findById(id)
                .orElseThrow(() ->
                        new ResourceNotFoundException(
                                "Customer not found with ID: " + id
                        )
                );
    }


    public void deleteCustomer(Long id) {
        customerRepository.deleteById(id);
    }
}
