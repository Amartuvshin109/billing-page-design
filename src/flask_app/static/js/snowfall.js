// Snowfall effect
function createSnowflake() {
    const snowflake = document.createElement('div');
    snowflake.innerHTML = '❄';
    snowflake.classList.add('snowflake');
    snowflake.style.left = Math.random() * 100 + 'vw';
    snowflake.style.animationDuration = Math.random() * 3 + 5 + 's';
    snowflake.style.opacity = Math.random();
    snowflake.style.fontSize = Math.random() * 10 + 10 + 'px';
    snowflake.style.color = '#ffffff';
    
    const container = document.getElementById('snowfall-container');
    if (container) {
        container.appendChild(snowflake);
        
        setTimeout(() => {
            snowflake.remove();
        }, 8000);
    }
}

// Create snowflakes periodically
if (document.getElementById('snowfall-container')) {
    setInterval(createSnowflake, 200);
}
