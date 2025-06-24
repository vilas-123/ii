// Animate
function scrollWaypointInit(items, trigger) {
    items.each(function() {
        var element = $(this),
            osAnimationClass = element.data("animation"),
            osAnimationDelay = element.attr('data-animation-delay');

        element.css({
            '-webkit-animation-delay': osAnimationDelay,
            '-moz-animation-delay': osAnimationDelay,
            'animation-delay': osAnimationDelay
        });

        var trigger = (trigger) ? trigger : element;

        trigger.waypoint(function() {
            element.addClass('animated').addClass(osAnimationClass);
        }, {
            // triggerOnce: true,
            offset: '80%'
        });
    });
}

$(document).ready(function() {
    scrollWaypointInit($('.animateMe'));

    // Toggler header menu
    $('.toggler-bar').click(function() {
        $('.toggler-siderbar').toggleClass('open-menu');
    });

    // $(".custom-selectbox").select2();

    // $('select[data-role="select2"]').select2({
    //     width: '100%'
    // });

    // key industry slider
    // $('.key-industry-slider').slick({
    //     slidesToShow: 3,
    //     slidesToScroll: 1,
    //     autoplay: true,
    //     speed: 2000,
    //     autoplaySpeed: 3000,
    //     arrows: true,
    //     dots: false,
    //     infinite: true,
    //     cssEase: 'ease-in-out',
    //     touchThreshold: 100,
    //     responsive: [{
    //             breakpoint: 575,
    //             settings: {
    //                 slidesToShow: 2,
    //                 slidesToScroll: 1,
    //                 infinite: true,
    //                 dots: false
    //             }
    //         },
    //         {
    //             breakpoint: 420,
    //             settings: {
    //                 slidesToShow: 1,
    //                 slidesToScroll: 1
    //             }
    //         }
    //     ]
    // });

    // // key industry slider
    // $('.industry-event-slider').slick({
    //     slidesToShow: 3,
    //     slidesToScroll: 1,
    //     autoplay: true,
    //     speed: 2000,
    //     autoplaySpeed: 3000,
    //     arrows: false,
    //     dots: true,
    //     infinite: true,
    //     cssEase: 'ease-in-out',
    //     touchThreshold: 100,
    //     responsive: [{
    //             breakpoint: 1200,
    //             settings: {
    //                 slidesToShow: 2,
    //                 slidesToScroll: 1,
    //                 infinite: true,
    //                 dots: true
    //             }
    //         },
    //         {
    //             breakpoint: 600,
    //             settings: {
    //                 slidesToShow: 1,
    //                 slidesToScroll: 1
    //             }
    //         }
    //     ]
    // });

    // // Thematic View slider
    // $('.thematic-company-slider').slick({
    //     slidesToShow: 2,
    //     slidesToScroll: 1,
    //     autoplay: true,
    //     speed: 2000,
    //     autoplaySpeed: 3000,
    //     arrows: false,
    //     dots: false,
    //     infinite: true,
    //     cssEase: 'ease-in-out',
    //     touchThreshold: 100,
    //     verticalSwiping: false,
    //     responsive: [{
    //         breakpoint: 575,
    //         settings: {
    //             slidesToShow: 1,
    //             slidesToScroll: 1,
    //             infinite: true,
    //             dots: true
    //         }
    //     }]
    // });


    // // Customer Reference List slider
    // $('.customer-reference-list-slider').slick({
    //     slidesToShow: 1,
    //     slidesToScroll: 1,
    //     // autoplay: true,
    //     speed: 2000,
    //     autoplaySpeed: 3000,
    //     arrows: false,
    //     dots: false,
    //     infinite: true,
    //     cssEase: 'ease-in-out',
    //     touchThreshold: 100,
    //     verticalSwiping: false,
    // });

    // // Account Insights List slider
    // $('.account-insights-list-slider').slick({
    //     slidesToShow: 1,
    //     slidesToScroll: 1,
    //     // autoplay: true,
    //     speed: 2000,
    //     autoplaySpeed: 3000,
    //     arrows: false,
    //     dots: false,
    //     infinite: true,
    //     cssEase: 'ease-in-out',
    //     touchThreshold: 100,
    //     verticalSwiping: false,
    // });


    // $('.industry-assets-slide-tab').click(function() {
    //     // Account Insights List slider
    //     $('.account-insights-list-slider2').slick({
    //         slidesToShow: 1,
    //         slidesToScroll: 1,
    //         // autoplay: true,
    //         speed: 2000,
    //         autoplaySpeed: 3000,
    //         arrows: false,
    //         dots: false,
    //         infinite: true,
    //         cssEase: 'ease-in-out',
    //         touchThreshold: 100,
    //         verticalSwiping: false,
    //     });
    // });



    $("tr.themetic-change").on('click', function(e) {});

    // show dropdown on hover
    // $('.ui.menu  .ui.dropdown').dropdown({
    //     on: 'hover'
    // });
    // $('.dropdown').dropdown();

    // tabs
    // $('.tabs-ul .item').tab();

    // Collapse accordian
    $('.accordion').accordion({ exclusive: true });
    $('.thematic-view .accordion').accordion({ exclusive: true });

    // Responsive Sidebar
    // $('.ui.sidebar').sidebar({
    //     context: $('.ui.pushable.segment'),
    //     transition: 'overlay'
    // }).sidebar('attach events', '#mobile_item');

    // Search Modal
    $('#btnModal').click(function() {
        $('.search-modal').modal('show');
    });

    // ppt and pdf modal
    $('.ppt-modal').click(function() {
        $('#ppt-modal-open').modal('show');
    });
    $('.pdf-modal').click(function() {
        $('#pdf-modal-open').modal('show');
    });

    // Customer Reference modal
    // $('#customer-reference-modal').click(function() {
    //     $('.customer-reference-modal-open').modal('show');
    //     // Customer Reference List slider
    //     $('.customer-reference-list-slider-modal').slick({
    //         slidesToShow: 1,
    //         slidesToScroll: 1,
    //         // autoplay: true,
    //         speed: 2000,
    //         autoplaySpeed: 3000,
    //         arrows: false,
    //         dots: false,
    //         infinite: true,
    //         cssEase: 'ease-in-out',
    //         touchThreshold: 100,
    //         verticalSwiping: false,
    //     });
    // });
    // $('.customer-reference-modal-open').modal({
    //     closable: true
    // });
    // $('.customer-reference-modal-open').on('shown.bs.modal', function(e) {

    // })

});