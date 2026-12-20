FROM openpolicyagent/opa:1.10.1
COPY policies /policies
ENTRYPOINT ["/opa"]
CMD ["run", "--server", "--addr=127.0.0.1:8181", "--log-level=warn", "/policies/banking.rego"]
