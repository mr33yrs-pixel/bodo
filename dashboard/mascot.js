const mascotPlaceholder = document.getElementById('mascot-placeholder');

const mascotSVG = `
<svg id="mascot-svg" viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg">
    <!-- Body -->
    <rect id="body" x="50" y="70" width="100" height="80" rx="20" fill="#1e293b" stroke="#00f2fe" stroke-width="4" />
    
    <!-- Face / Screen -->
    <rect id="screen" x="65" y="85" width="70" height="40" rx="5" fill="#0f172a" stroke="#4facfe" stroke-width="2" />
    
    <!-- Eyes -->
    <g id="eyes">
        <circle id="left-eye" cx="85" cy="105" r="5" fill="#00f2fe">
            <animate attributeName="opacity" values="1;0.2;1" dur="3s" repeatCount="indefinite" />
        </circle>
        <circle id="right-eye" cx="115" cy="105" r="5" fill="#00f2fe">
            <animate attributeName="opacity" values="1;0.2;1" dur="3s" repeatCount="indefinite" />
        </circle>
    </g>

    <!-- Antenna -->
    <line x1="100" y1="70" x2="100" y2="40" stroke="#00f2fe" stroke-width="4" />
    <circle id="antenna-top" cx="100" cy="40" r="8" fill="#00f2fe" />

    <!-- Claws/Arms -->
    <g id="left-arm">
        <path d="M50 110 Q20 110 30 80" stroke="#00f2fe" stroke-width="4" fill="none" />
        <path id="left-claw" d="M25 75 L35 85 L25 95" stroke="#00f2fe" stroke-width="4" fill="none" />
    </g>
    <g id="right-arm">
        <path d="M150 110 Q180 110 170 80" stroke="#00f2fe" stroke-width="4" fill="none" />
        <path id="right-claw" d="M175 75 L165 85 L175 95" stroke="#00f2fe" stroke-width="4" fill="none" />
    </g>
</svg>
`;

mascotPlaceholder.innerHTML = mascotSVG;

// Animation States logic
function setAgentState(state) {
    const statusBadge = document.getElementById('agent-status');
    const antenna = document.getElementById('antenna-top');
    const eyes = document.querySelectorAll('#eyes circle');

    switch(state) {
        case 'IDLE':
            statusBadge.innerText = "Aman pak (Idle)";
            statusBadge.style.background = "linear-gradient(90deg, #00f2fe, #4facfe)";
            anime({
                targets: '#antenna-top',
                fill: '#00f2fe',
                scale: 1,
                duration: 500
            });
            break;
        case 'THINKING':
            statusBadge.innerText = "Lagi Mikir pak...";
            statusBadge.style.background = "linear-gradient(90deg, #f6d365, #fda085)";
            anime({
                targets: '#antenna-top',
                fill: '#f6d365',
                scale: [1, 1.5, 1],
                duration: 1000,
                loop: true
            });
            break;
        case 'SEARCHING':
            statusBadge.innerText = "Lagi Nyari pak!";
            statusBadge.style.background = "linear-gradient(90deg, #84fab0, #8fd3f4)";
            anime({
                targets: '#mascot-svg',
                translateX: [-10, 10],
                duration: 1000,
                direction: 'alternate',
                loop: true,
                easing: 'easeInOutSine'
            });
            break;
        case 'BETTING':
            statusBadge.innerText = "Gas Tipis-Tipis pak!";
            statusBadge.style.background = "linear-gradient(90deg, #ff9a9e, #fad0c4)";
            anime({
                targets: '#eyes circle',
                r: [5, 8, 5],
                fill: '#ff0055',
                duration: 500,
                loop: true
            });
            break;
    }
}
