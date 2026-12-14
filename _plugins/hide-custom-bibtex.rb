module Jekyll
  module HideCustomBibtex
    MONTHS = {
      'jan' => 'January', 'feb' => 'February', 'mar' => 'March', 'apr' => 'April',
      'may' => 'May', 'jun' => 'June', 'jul' => 'July', 'aug' => 'August',
      'sep' => 'September', 'oct' => 'October', 'nov' => 'November', 'dec' => 'December'
    }.freeze

    def hideCustomBibtex(input)
	    keywords = @context.registers[:site].config['filtered_bibtex_keywords']

	    keywords.each do |keyword|
		    input = input.gsub(/^.*\b#{keyword}\b *= *\{.*$\n/, '')
	    end

      # Clean superscripts in author lists
      input = input.gsub(/^.*\bauthor\b *= *\{.*$\n/) { |line| line.gsub(/[*†‡§¶‖&^]/, '') }

      # Write months in full, in braces: month = dec -> month = {December}
      input = input.gsub(/^(\s*month\s*=\s*)\{?([A-Za-z]+)\}?(,?)[ \t]*$/) do
        name = MONTHS[$2.downcase[0, 3]]
        name ? "#{$1}{#{name}}#{$3}" : $&
      end

      return input
    end
  end
end

Liquid::Template.register_filter(Jekyll::HideCustomBibtex)
