using Microsoft.AspNetCore.Mvc;

namespace OrdersService.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    public class OrdersController : ControllerBase
    {
        private readonly HttpClient _httpClient;

        public OrdersController(IHttpClientFactory httpClientFactory)
        {
            _httpClient = httpClientFactory.CreateClient();
        }

        [HttpGet("{productId}")]
        public async Task<IActionResult> CreateOrder(string productId)
        {
            var response = await _httpClient.GetAsync($"http://inventory-service:8080/api/inventory/{productId}");
            var content = await response.Content.ReadAsStringAsync();
            Console.WriteLine($"Respuesta desde inventory-service: {content}");

            return Ok(new
            {
                OrderStatus = "Created",
                RequestedBy = Environment.MachineName,
                InventoryResponse = content
            });
        }
    }
}
